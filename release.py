#!/usr/bin/env python3
"""Prepare a versioned archive and, with --sign, its signed release description.

Stable (default) archives the committed rules. Beta (--channel beta) is a superset of stable: the same
files plus a Preview format for each dated Standard and the preview cards under beta/, with the
pre-release version in beta/channel.json. --promote moves preview test cards into stable.
"""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import re
import subprocess
import tarfile

os.chdir(Path(__file__).resolve().parent)
STABLE = r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)"
PATHS = ["LICENSE", "manifest.json", "formats", "ruleset", "test-cards"]
parser = argparse.ArgumentParser()
parser.add_argument("--channel", choices=["stable", "beta"], default="stable")
parser.add_argument("--sign", action="store_true")
parser.add_argument("--notes", help="One short line for the app")
parser.add_argument("--promote", nargs="+", metavar="CARD",
                    help="Move preview test cards from beta/ into stable without the preview status, then stop")
args = parser.parse_args()


def promote(ids):
    for card in ids:
        if not re.fullmatch(r"[A-Za-z0-9-]+", card):
            parser.error(f"Not a card number: {card}")
        found = list(Path("beta/test-cards").rglob(f"{card}.json"))
        if len(found) != 1:
            parser.error(f"{card} is not a preview card under beta/test-cards.")
        source = found[0]
        target = Path(*source.parts[1:])
        if target.exists():
            parser.error(f"{target} already exists.")
        data = json.loads(source.read_text())
        if data.pop("status", None) != "preview":
            parser.error(f"{source} has no preview status.")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
        subprocess.run(["git", "rm", "-q", source], check=True)
        subprocess.run(["git", "add", target], check=True)
        print("promoted", card, "->", target)
    print("Review, bump pack_version for the stable release and commit.")


if args.promote:
    promote(args.promote)
    raise SystemExit
if subprocess.check_output(["git", "status", "--porcelain"]):
    parser.error("Commit your changes first.")
m = json.loads(Path("manifest.json").read_text())
stable = m["pack_version"]
if not re.fullmatch(STABLE, stable):
    parser.error("Use a stable semantic version.")
committed = subprocess.run(["git", "-c", "tar.umask=0022", "archive", "--format=tar", "HEAD", *PATHS], check=True,
                           capture_output=True).stdout


def numbers(v):
    return tuple(int(x) for x in v.split("-")[0].split("."))


if args.channel == "stable":
    v, data, feed_name = stable, committed, "onepiece.json"
    with tarfile.open(fileobj=io.BytesIO(data)) as tar:
        for member in tar:
            if member.isfile() and member.name.endswith(".json") and json.loads(tar.extractfile(member).read()).get("status"):
                parser.error(f"{member.name} has a status: stable releases carry only released cards.")
    with tarfile.open(fileobj=io.BytesIO(data)) as tar:
        if any(member.name.startswith("formats/preview-") for member in tar):
            parser.error("The Preview format belongs to beta releases only.")
    with tarfile.open(fileobj=io.BytesIO(data)) as tar:
        for member in tar:
            if member.isfile() and member.name.startswith("formats/"):
                fmt = json.loads(tar.extractfile(member).read())
                if fmt.get("beta") or fmt.get("resource_variants"):
                    parser.error(f"{member.name} is a beta format: beta formats belong to beta releases only.")
else:
    channel = json.loads(Path("beta/channel.json").read_text())
    v, min_engine = channel["pack_version"], channel["min_engine"]
    if not re.fullmatch(STABLE + r"-beta\.([1-9]\d*)", v) or numbers(v) <= numbers(stable):
        parser.error("beta/channel.json needs the next version as a beta, e.g. 0.1.2-beta.1 after 0.1.1.")
    if not re.fullmatch(STABLE, min_engine) or numbers(min_engine) < numbers(m["min_engine"]):
        parser.error("beta/channel.json needs a minimum engine at least the stable one.")
    m.update(pack_version=v, min_engine=min_engine)
    overlay = subprocess.run(["git", "-c", "tar.umask=0022", "archive", "--format=tar", "HEAD", "beta"], check=True,
                             capture_output=True).stdout
    files, mtime = {}, 0
    with tarfile.open(fileobj=io.BytesIO(committed)) as tar:
        for member in tar:
            if member.isfile():
                files[member.name] = tar.extractfile(member).read()
                mtime = member.mtime
    files["manifest.json"] = (json.dumps(m, indent=2, ensure_ascii=False) + "\n").encode()
    with tarfile.open(fileobj=io.BytesIO(overlay)) as tar:
        previews = any(member.isfile() and member.name.startswith("beta/test-cards/cards/") for member in tar)
    # Preview = each dated Standard (same blocks, bans and pairs) plus preview cards, only while there are preview cards.
    for name in sorted(files) if previews else []:
        hit = re.fullmatch(r"formats/standard-(\d{4}-\d\d-\d\d)\.json", name)
        if hit:
            fmt = json.loads(files[name])
            fmt.update(id=f"preview-{hit[1]}", name="Preview", allow_preview=True)
            files[f"formats/preview-{hit[1]}.json"] = (json.dumps(fmt, indent=2) + "\n").encode()
    with tarfile.open(fileobj=io.BytesIO(overlay)) as tar:
        for member in tar:
            if not member.isfile() or member.name == "beta/channel.json":
                continue
            name = member.name.removeprefix("beta/")
            body = tar.extractfile(member).read()
            if name.startswith("test-cards/cards/") and json.loads(body).get("status") != "preview":
                parser.error(f"{member.name} needs \"status\": \"preview\".")
            if name.startswith("test-cards/cards/") and name in files:
                parser.error(f"{name} is already a released card: promote or remove the preview copy.")
            if name in files:
                print("beta replaces", name)
            if name.startswith("formats/"):
                fmt = json.loads(body)
                if not fmt.get("beta") and not fmt.get("allow_preview"):
                    parser.error(f"{member.name} needs \"beta\": true: a format of the beta channel is a test format.")
                # An event format dated like a Standard list keeps that list's card pool, bans and pairs.
                dated = re.fullmatch(r"formats/.+-(\d{4}-\d\d-\d\d)\.json", name)
                standard = dated and files.get(f"formats/standard-{dated[1]}.json")
                if standard:
                    std = json.loads(standard)
                    for key in ["legal_blocks", "banned", "banned_pairs", "restricted", "effective_on"]:
                        if fmt.get(key) != std.get(key):
                            parser.error(f"{member.name}: `{key}` differs from formats/standard-{dated[1]}.json; copy it again.")
            files[name] = body
    out = io.BytesIO()
    with tarfile.open(fileobj=out, mode="w", format=tarfile.GNU_FORMAT) as tar:
        for name in sorted(files):
            info = tarfile.TarInfo(name)
            info.size, info.mode, info.mtime = len(files[name]), 0o644, mtime
            tar.addfile(info, io.BytesIO(files[name]))
    data, feed_name = out.getvalue(), "onepiece-beta.json"
out = Path("dist")
out.mkdir(exist_ok=True)
archive = out / f"tcggym-onepiece-v{v}.tar"
archive.write_bytes(data)
digest = hashlib.sha256(data).hexdigest()
(out / (archive.name + ".sha256")).write_text(f"{digest}  {archive.name}\n")
print(args.channel, archive, digest)
# Match the app's normalized contents digest for offline upgrades.
with tarfile.open(archive) as tar:
    files = sorted((m.name.removeprefix("test-cards/"), tar.extractfile(m).read().decode())
                   for m in tar if m.isfile() and m.name.endswith(".json"))
contents = json.dumps(files, separators=(",", ":"), ensure_ascii=False).encode()
print("bundled_sha256", v, hashlib.sha256(contents).hexdigest())
if args.sign:
    if not args.notes or not 1 <= len(args.notes.strip()) <= 160 or not args.notes.isprintable():
        parser.error("Supply --notes with up to 160 characters.")
    release = dict(id=m["pack_id"], version=v, min_engine=m["min_engine"], sha256=digest,
                   url=f"https://github.com/pyrotank41/tcggym-onepiece/releases/download/v{v}/{archive.name}",
                   notes=args.notes.strip())
    body = out / "release.json"
    body.write_text(json.dumps(release, separators=(",", ":")))
    subprocess.run(["tauri", "signer", "sign", "--app-version", v, body], check=True)
    signed = json.dumps(dict(payload=body.read_text(), signature=(out / "release.json.sig").read_text().strip())) + "\n"
    (out / feed_name).write_text(signed)
    if args.channel == "beta":
        # The version's own release also serves it as onepiece.json, so a room can request this exact version.
        (out / f"v{v}").mkdir(exist_ok=True)
        (out / f"v{v}" / "onepiece.json").write_text(signed)
