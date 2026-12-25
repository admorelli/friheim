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
clone_or_update https://github.com/admorelli/friheim-client.git client main 04704fbaadc5a245fc31708bdcffdd66a04da52f
clone_or_update https://github.com/admorelli/friheim-server.git server rustnarok 3124da692cc65e6fff80b39feac51a60197d4509
clone_or_update https://github.com/admorelli/friheim-launcher.git launcher master f20964694a6c6b6c8b32cdf07f58c55969289d7a
clone_or_update https://github.com/admorelli/friheim-translation.git tools/ROenglishRE master df5d70601372d358f4779820b999cc82cac2b961
clone_or_update https://github.com/admorelli/friheim-tools.git tools/ro-toolkit develop d7e516cd506e6db224c8180b5787dd89ba1b9154
clone_or_update https://github.com/admorelli/friheim-ui-sdk.git plugins/friheim-ui-sdk main 70dd0cdd5d4737631c0775ed6e08a55406342f25
clone_or_update https://github.com/admorelli/friheim-market-ui.git plugins/friheim-market-ui main 005a6f48c7752218e414f57c4796960b7daeca52
clone_or_update https://github.com/admorelli/friheim-assets.git friheim-assets main 67608e2f309d6ccda73513942346c09ab534ba3f

echo
echo "Component commits:"
for d in client server launcher tools/ROenglishRE tools/ro-toolkit plugins/friheim-ui-sdk plugins/friheim-market-ui friheim-assets; do
  printf '%-22s %s\n' "$d" "$(git -C "$d" rev-parse --short HEAD)"
done
