#!/usr/bin/env bash
# Package the public guide for a normal static host without compiling a server.
set -euo pipefail

root=$(cd "$(dirname "$0")/.." && pwd)
output=${1:-"$root/build/authguidance-static.zip"}
stage=$(mktemp -d)
trap 'rm -rf "$stage"' EXIT
source "$root/azure/public-files.sh"
for asset in "${public_files[@]}"; do
  mkdir -p "$stage/site/$(dirname "$asset")"
  cp "$root/$asset" "$stage/site/$asset"
done

python3 - "$stage/site" <<'PY'
from pathlib import Path
import sys
site = Path(sys.argv[1])
for page in site.glob("*.html"):
    html = page.read_text().replace('<html lang="en">', '<html lang="en" data-static-demo>', 1)
    page.write_text(html)
PY

mkdir -p "$(dirname "$output")"
(cd "$stage/site" && zip -qr "$stage/static.zip" .)
unzip -tq "$stage/static.zip"
mv "$stage/static.zip" "$output"
