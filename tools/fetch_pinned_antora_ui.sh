#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
target=vendor/antora-ui/ui-bundle.zip
pin=$(cat vendor/antora-ui/ui-bundle.pin.sha256)
[[ "$pin" =~ ^[a-f0-9]{64}$ ]]
url=$(awk '$1 == "url:" && $2 ~ /gitlab.com.*\/jobs\/[0-9]+\/artifacts/ {print $2}' antora-playbook.yml)
[[ "$url" =~ ^https://gitlab\.com/antora/antora-ui-default/-/jobs/[0-9]+/artifacts/raw/build/ui-bundle\.zip$ ]]
if [[ -f "$target" ]]; then
  printf '%s  %s\n' "$pin" "$target" | sha256sum -c -
  exit
fi
temp=$(mktemp "${target}.XXXXXX")
trap 'rm -f -- "$temp"' EXIT
curl --fail --location --retry 2 --output "$temp" "$url"
printf '%s  %s\n' "$pin" "$temp" | sha256sum -c -
mv -- "$temp" "$target"
