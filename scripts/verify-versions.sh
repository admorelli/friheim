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

check_commit client 3db0b44ffb91fdc228bdb71cf9cf892ab1431dfd
check_commit server 66d171f314458655c94b8d96fb3255ee23249be1
check_commit launcher 8cacf3e6239c8c779cac27102acf239c2efd1bcb
check_commit tools/ROenglishRE df5d70601372d358f4779820b999cc82cac2b961
check_commit tools/ro-toolkit d7e516cd506e6db224c8180b5787dd89ba1b9154
check_commit plugins/friheim-ui-sdk bfc027b771c3d28f38d7f5703e54b855cf87199e
check_commit plugins/friheim-market-ui b8ced39dc97fb97ddd84f993f439867e8f1cdaba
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
