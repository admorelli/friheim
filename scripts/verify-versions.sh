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

check_commit client 9ce5ec0405e0d13923e32e87999f9ddb37d715da
check_commit server b732bd4df4b59bc7e097eab46f1b2d6199456ef3
check_commit launcher 03041dc685fb97c4404142606fb4557f79fe1c5d
check_commit tools/ROenglishRE df5d70601372d358f4779820b999cc82cac2b961
check_commit tools/ro-toolkit d7e516cd506e6db224c8180b5787dd89ba1b9154
check_commit plugins/friheim-ui-sdk 97e078302053d4f8f2e7689f5cc55a838908ac47
check_commit plugins/friheim-market-ui cbcdb5a55f5955aa97c87af64f38dd23273f1ca5
check_commit friheim-assets c6e14e1548d2e028de2ca9ba57ca2c6d0bc435c7

# Pinned game data: iRO Dec-25-2026, PACKETVER 20250402 (versions.lock.json).
EXPECTED_DATA_GRF_SHA256=d7dc67d09e8a9db0ccde68b93e86483dd03eb01d1405d1d779c41df6cfe75ba1
EXPECTED_DATA_GRF_SIZE=4880805413
if [ -f game-data/data.grf ]; then
  actual_sha256="$(sha256sum game-data/data.grf | awk '{print $1}')"
  actual_size="$(stat -c%s game-data/data.grf)"
  echo "data.grf sha256: $actual_sha256"
  echo "data.grf size: $actual_size"
  if [ "$actual_sha256" != "$EXPECTED_DATA_GRF_SHA256" ] || [ "$actual_size" != "$EXPECTED_DATA_GRF_SIZE" ]; then
    echo "MISMATCH game-data/data.grf expected $EXPECTED_DATA_GRF_SHA256/$EXPECTED_DATA_GRF_SIZE"
    exit 1
  fi
  echo "OK game-data/data.grf pinned iRO Dec-25-2026"
else
  echo "data.grf: not present (player-supplied via friheim-fetch-data; pinned hash in versions.lock.json)"
fi
