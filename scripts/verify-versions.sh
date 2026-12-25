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

check_commit client 04704fbaadc5a245fc31708bdcffdd66a04da52f
check_commit server 3124da692cc65e6fff80b39feac51a60197d4509
check_commit launcher 62218c6588e592fb8c1caefecfef4a02ac330199
check_commit tools/ROenglishRE df5d70601372d358f4779820b999cc82cac2b961
check_commit tools/ro-toolkit d7e516cd506e6db224c8180b5787dd89ba1b9154

if [ -f game-data/data.grf ]; then
  echo "data.grf sha256: $(sha256sum game-data/data.grf | awk '{print $1}')"
  echo "data.grf size: $(stat -c%s game-data/data.grf)"
else
  echo "data.grf: not present (player-supplied; hash not locked yet)"
fi
