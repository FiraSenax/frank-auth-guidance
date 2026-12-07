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
    if page.name == "index.html":
        html = html.replace("Check my methods</a>", "Open sample methods</a>")
        html = html.replace('<section class="split-band">', '''<section class="wrap static-links"><h2>Try a live sign-in</h2><p>This copy runs fictional accounts locally. Assigned frank.cloud pilot users can open the separately hosted apps. <a href="https://frank-authguidance.azurewebsites.net/checker.html">App A · own registrations</a> · <a href="https://frank-authguidance-proof.azurewebsites.net/checker.html">App B · access test</a></p></section><section class="split-band">''')
        html = html.replace('<a href="checker.html"><div><p class="kicker"><b>A', '<a href="https://frank-authguidance.azurewebsites.net/checker.html"><div><p class="kicker"><b>A')
        html = html.replace('id="test-link" href="compare.html"', 'id="test-link" href="https://frank-authguidance-proof.azurewebsites.net/checker.html"')
    page.write_text(html)
PY

mkdir -p "$(dirname "$output")"
(cd "$stage/site" && zip -qr "$stage/static.zip" .)
unzip -tq "$stage/static.zip"
mv "$stage/static.zip" "$output"
