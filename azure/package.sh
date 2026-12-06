#!/usr/bin/env bash
# Build a framework-dependent deploy ZIP for the .NET Linux App Service stack.
set -euo pipefail

project_root=$(cd "$(dirname "$0")/.." && pwd)
output=${1:-"$project_root/build/auth-guidance-app.zip"}
stage=$(mktemp -d)
trap 'rm -rf "$stage"' EXIT

project="$project_root/server/AuthGuidance.csproj"
dotnet restore "$project" --locked-mode
dotnet publish "$project" -c Release --no-restore -o "$stage/app" \
  -p:UseAppHost=false -p:DebugType=None -p:DebugSymbols=false

mkdir -p "$stage/app/public/assets/fonts" "$stage/app/public/azure" "$stage/app/public/server"
public_files=(
  index.html guides.html checker.html azure.html front-door.html migration.html
  README.md LICENSE ARTWORK.md azure/README.md server/README.md
  assets/site.css assets/guides.css assets/azure.css assets/checker.js assets/mark.svg
  assets/touch.webp assets/backup.webp assets/fonts/manrope-variable.ttf assets/fonts/OFL.txt
)
for asset in "${public_files[@]}"; do
  cp "$project_root/$asset" "$stage/app/public/$asset"
done

mkdir -p "$(dirname "$output")"
(cd "$stage/app" && zip -q -r "$stage/deploy.zip" .)
unzip -tq "$stage/deploy.zip"
mv "$stage/deploy.zip" "$output"
printf 'Deployment ZIP: %s\n' "$output"
