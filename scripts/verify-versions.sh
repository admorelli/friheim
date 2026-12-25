#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

check_commit() {
  local dir="$1" expected="$2"
  if [ ! -d "$dir/.git" ]; then echo "MISSING $dir"; return 1; fi
  local actual
  actual="$(git -C "$dir" rev-parse HEAD)"
  if [ "$actual" != "$expected" ]; then
    echo "MISMATCH $dir expected $expected got $actual"
    return 1
  fi
  echo "OK $dir $actual"
}

check_commit client 2713fefb5b261974e345b304919f7d4bdb4d0eb7
check_commit server bcd27aecd4794f733cc74b445bd2a52115dcbea8
check_commit launcher 21a548277189fecf1c24f61565337158c4ab19a9
check_commit tools/ROenglishRE 0684eddba47f87f6c77a14c25416e86a35d30461
check_commit tools/ro-toolkit 175557343a589b4c0b93af19ab3e02d96eb7c803

if [ -f game-data/data.grf ]; then
  echo "data.grf sha256: $(sha256sum game-data/data.grf | awk '{print $1}')"
  echo "data.grf size: $(stat -c%s game-data/data.grf)"
else
  echo "data.grf: not present (player-supplied; hash not locked yet)"
fi
