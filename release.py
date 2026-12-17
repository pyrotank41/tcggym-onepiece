#!/usr/bin/env python3
"""Prepare a versioned archive and, with --sign, its signed release description."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tarfile

os.chdir(Path(__file__).resolve().parent)
parser = argparse.ArgumentParser()
parser.add_argument("--sign", action="store_true")
parser.add_argument("--notes", help="One short line for the app")
args = parser.parse_args()
if subprocess.check_output(["git", "status", "--porcelain"]):
    parser.error("Commit your changes first.")
m = json.loads(Path("manifest.json").read_text())
v = m["pack_version"]
if not re.fullmatch(r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)", v):
    parser.error("Use a stable semantic version.")
out = Path("dist")
out.mkdir(exist_ok=True)
archive = out / f"tcggym-onepiece-v{v}.tar"
subprocess.run(["git", "-c", "tar.umask=0022", "archive", "--format=tar", "-o", archive,
                "HEAD", "LICENSE", "manifest.json", "formats", "ruleset", "test-cards"], check=True)
digest = hashlib.sha256(archive.read_bytes()).hexdigest()
(out / (archive.name + ".sha256")).write_text(f"{digest}  {archive.name}\n")
print(archive, digest)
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
    signed = dict(payload=body.read_text(), signature=(out / "release.json.sig").read_text().strip())
    (out / "onepiece.json").write_text(json.dumps(signed) + "\n")
