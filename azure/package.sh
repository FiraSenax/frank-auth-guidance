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
  index.html guides.html checker.html azure.html front-door.html migration.html compare.html
  README.md LICENSE ARTWORK.md azure/README.md server/README.md azure/PILOT.md
  assets/architecture/access-{de,en}.svg assets/architecture/azure-{de,en}.svg assets/architecture/hosting-{f1,medium,best,options}-{de,en}.svg assets/architecture/azure-studio.webp
  assets/method-cards/{windows,mac,phone,key}-{de,en}.{svg,webp}
  assets/methods/{windows,mac,phone,key,push,password,sms,totp,oath-token,recovery-email,tap}.webp
  assets/visuals/{index.html,de.html,gallery.css,catalog.json} assets/visuals/hosting-{de,en}.html assets/visuals/sheet-{windows,mac,phone,key,overview}-{de,en}.html assets/visuals/four-methods-{de,en}.{svg,webp}
  assets/workday.webp assets/prism-key.webp assets/prism-proof.webp assets/prism-windows.webp assets/prism-mac.webp assets/prism-phone.webp assets/studio.css
  assets/key-study.webp assets/edge-study.webp assets/methods-study.webp assets/rollout-study.webp
  assets/pilot.css assets/model.css assets/method-profile.json assets/hardware-catalog.json assets/profile.js
  assets/site.css assets/guides.css assets/azure.css assets/methods.js assets/checker.js assets/mark.svg
  assets/touch.webp assets/backup.webp assets/fonts/manrope-variable.ttf assets/fonts/OFL.txt
)
for asset in "${public_files[@]}"; do
  mkdir -p "$stage/app/public/$(dirname "$asset")"
  cp "$project_root/$asset" "$stage/app/public/$asset"
done

mkdir -p "$(dirname "$output")"
(cd "$stage/app" && zip -q -r "$stage/deploy.zip" .)
unzip -tq "$stage/deploy.zip"
mv "$stage/deploy.zip" "$output"
printf 'Deployment ZIP: %s\n' "$output"
