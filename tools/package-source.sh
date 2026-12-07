#!/usr/bin/env bash
# Export the committed project, including its build and verification tools.
set -euo pipefail

root=$(cd "$(dirname "$0")/.." && pwd)
output=${1:-"$root/build/authguidance-build-kit.zip"}
revision=${2:-HEAD}
stage=$(mktemp -d)
trap 'rm -rf "$stage"' EXIT

git -C "$root" archive --format=zip --prefix=authguidance-build-kit/ \
  --output="$stage/authguidance-build-kit.zip" "$revision"
python3 "$root/tools/check-public-archive.py" "$stage/authguidance-build-kit.zip"
mkdir -p "$(dirname "$output")"
mv "$stage/authguidance-build-kit.zip" "$output"
printf 'Source build kit: %s\n' "$output"
