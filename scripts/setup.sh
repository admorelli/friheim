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
clone_or_update https://github.com/admorelli/friheim-client.git client main 3db0b44ffb91fdc228bdb71cf9cf892ab1431dfd
clone_or_update https://github.com/admorelli/friheim-server.git server rustnarok 66d171f314458655c94b8d96fb3255ee23249be1
clone_or_update https://github.com/admorelli/friheim-launcher.git launcher master 8cacf3e6239c8c779cac27102acf239c2efd1bcb
clone_or_update https://github.com/admorelli/friheim-translation.git tools/ROenglishRE master df5d70601372d358f4779820b999cc82cac2b961
clone_or_update https://github.com/admorelli/friheim-tools.git tools/ro-toolkit develop d7e516cd506e6db224c8180b5787dd89ba1b9154
clone_or_update https://github.com/admorelli/friheim-ui-sdk.git plugins/friheim-ui-sdk main bfc027b771c3d28f38d7f5703e54b855cf87199e
clone_or_update https://github.com/admorelli/friheim-market-ui.git plugins/friheim-market-ui main b8ced39dc97fb97ddd84f993f439867e8f1cdaba
clone_or_update https://github.com/admorelli/friheim-assets.git friheim-assets main c6e14e1548d2e028de2ca9ba57ca2c6d0bc435c7

echo
echo "Component commits:"
for d in client server launcher tools/ROenglishRE tools/ro-toolkit plugins/friheim-ui-sdk plugins/friheim-market-ui friheim-assets; do
  printf '%-22s %s\n' "$d" "$(git -C "$d" rev-parse --short HEAD)"
done
