#!/usr/bin/env bash
# Build the version-matched, architecture-independent browser assets on Linux x64.
set -euo pipefail
SRC="$(realpath "${1:?usage: build-rune-web.sh SOURCE OUTPUT}")"
OUT="$(realpath -m "${2:?usage: build-rune-web.sh SOURCE OUTPUT}")"
CLI="$SRC/packages/cli/script/app-assets.ts"
# Older releases build their own (non-Rune) Web UI during CLI compilation.
if ! grep -Fqs 'Rune Web bundle not found' "$CLI"; then
  exit 0
fi
cd "$SRC/packages/desktop"
VERSION="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["version"])' "$SRC/../source.json")"
BINDGEN="$(awk '/^name = "wasm-bindgen"$/ { getline; gsub(/"/, "", $3); print $3; exit }' Cargo.lock)"
[[ "$BINDGEN" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]] || { echo "invalid wasm-bindgen version" >&2; exit 1; }
rustup toolchain install
rustup target add wasm32-unknown-unknown
if [ "$(wasm-bindgen --version 2>/dev/null || true)" != "wasm-bindgen $BINDGEN" ]; then
  cargo install wasm-bindgen-cli --version "$BINDGEN" --locked
fi
OPENCODE_VERSION="$VERSION" OPENCODE_CHANNEL=latest CARGO_INCREMENTAL=0 \
  pwsh -NoProfile -File scripts/web.ps1 -NoServe -Out "$OUT"
for asset in index.html boot.js app.js app_bg.wasm; do
  [ -s "$OUT/$asset" ] || { echo "missing Rune Web asset: $asset" >&2; exit 1; }
done
cp "$SRC/../source.json" "$OUT.source.json"
