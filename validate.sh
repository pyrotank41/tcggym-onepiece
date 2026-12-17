#!/bin/bash
# Supply a clone containing the pinned engine commit. Never edit that checkout.
set -euo pipefail
engine=$(cd "${1:?Pass the path to a TCGgym clone}" && pwd)
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
git -C "$engine" archive "$(cat engine.commit)" | tar -xf - -C "$tmp"
fixture="$tmp/tests/fixtures/onepiece"
rm -rf "$fixture"
mkdir -p "$fixture"
cp -R formats manifest.json ruleset test-cards "$fixture/"
cd "$tmp"
export RUST_TEST_THREADS=2
nice -n 12 cargo test --locked -j 2 -p tcggym-engine
