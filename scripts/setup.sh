#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

clone_or_update() {
  local url="$1" dir="$2" branch="$3" commit="${4:-}"
  if [ -d "$dir/.git" ]; then
    echo "Updating $dir ($branch)"
    git -C "$dir" fetch --depth 1 origin "$branch"
    git -C "$dir" checkout "$branch"
    git -C "$dir" pull --ff-only origin "$branch" || true
  else
    echo "Cloning $url -> $dir ($branch)"
    git clone --branch "$branch" "$url" "$dir"
  fi
  if [ -n "$commit" ]; then
    git -C "$dir" fetch origin "$commit" || git -C "$dir" fetch origin
    git -C "$dir" checkout --detach "$commit"
  fi
}

mkdir -p tools plugins
clone_or_update https://github.com/admorelli/friheim-client.git client main 6cbc0d3d6fff204d3111d9eea171848ffdadcbcf
clone_or_update https://github.com/admorelli/friheim-server.git server rustnarok bcd27aecd4794f733cc74b445bd2a52115dcbea8
clone_or_update https://github.com/admorelli/friheim-launcher.git launcher master 21a548277189fecf1c24f61565337158c4ab19a9
clone_or_update https://github.com/admorelli/friheim-translation.git tools/ROenglishRE master 0684eddba47f87f6c77a14c25416e86a35d30461
clone_or_update https://github.com/admorelli/friheim-tools.git tools/ro-toolkit develop 175557343a589b4c0b93af19ab3e02d96eb7c803
clone_or_update https://github.com/admorelli/friheim-ui-sdk.git plugins/friheim-ui-sdk main
clone_or_update https://github.com/admorelli/friheim-market-ui.git plugins/friheim-market-ui main

echo
echo "Component commits:"
for d in client server launcher tools/ROenglishRE tools/ro-toolkit plugins/friheim-ui-sdk plugins/friheim-market-ui; do
  printf '%-22s %s\n' "$d" "$(git -C "$d" rev-parse --short HEAD)"
done
