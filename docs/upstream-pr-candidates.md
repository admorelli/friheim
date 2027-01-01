# Friheim — upstream contribution candidates (PRs)

Initial list compiled on 2026-12-25 from the real patches on each
upstream (commits in the `admorelli/*` forks and local diffs not yet
published on the PC, confirmed by reading the files and `PROGRESS.md`;
cited tests are those recorded in that progress log). No PR/issue was
opened from this list — it is only inventory and prioritisation for
Allan's decision.

Forks and upstreams:

| Friheim fork | Upstream |
|---|---|
| `admorelli/friheim-client` | `kindraywind/rustnarok-client` |
| `admorelli/friheim-server` | `kindraywind/rathena` (branch `rustnarok`) |
| `admorelli/friheim-launcher` | `L1nkZ/rpatchur` |
| `admorelli/friheim-translation` | `llchrisll/ROenglishRE` |
| `admorelli/friheim-tools` | `zhaori96/ro-toolkit` |

## Disclosure rule (mandatory)

Any PR, issue or commit sent to an upstream project always declares AI
assistance, without exception and without hiding it in vague footers.
Canonical sentence:

> Prepared with AI assistance (Muse) and reviewed by the author.

The disclosure goes in the body of the PR/issue description (and, when
the project accepts it, as a `Co-authored-by` trailer or a note in the
commit). The human author (Allan) reviews, tests and owns the patch
before submitting; the AI submits nothing in its own name.

### Short PR description template

```markdown
## Problem
<what is broken/outdated, with evidence: error, versions, platform>

## Change
<what the patch does, in 2–4 lines; what it deliberately does NOT do>

## Tests
<commands run and result; fixtures covered>

Prepared with AI assistance (Muse) and reviewed by the author.
```

## Summary table (ordered by value/risk)

| # | Proposed title (EN) | Upstream | Size | Risk | Likely acceptance | Status |
|---|---|---|---|---|---|---|
| 1 | Fix build on current Rust: disambiguate `advisory_lock::AdvisoryFileLock::try_lock` | L1nkZ/rpatchur | ~3 lines | Minimal | High | **open** — [PR #49](https://github.com/L1nkZ/rpatchur/pull/49), branch `pr/fix-try-lock` (`6ff6179`), tests 23/23, opened 2026-12-25 |
| 2 | gruf: drop nom/bincode/encoding, parse GRF/THOR with manual LE readers | L1nkZ/rpatchur | Medium | Low–medium (format) | Medium–high | **open** — [PR #50](https://github.com/L1nkZ/rpatchur/pull/50), branch `pr/gruf-drop-nom-bincode-encoding` (`aeea319`), 17/17 gruf tests, opened 2026-12-25 |
| 3 | Update dependencies: reqwest 0.13 (rustls), clap 4, serde_yaml 0.9, edition 2021 | L1nkZ/rpatchur | Large | Medium | Medium | **open** — [PR #51](https://github.com/L1nkZ/rpatchur/pull/51), branch `pr/update-dependencies` (`5002c2b`, 3 commits tested on top of #1's commit), 23/23 tests per commit, opened 2026-12-25 |
| 4 | Add Docker Compose self-hosting example for the rustnarok branch | kindraywind/rathena | ~180 new lines | Low | Medium | candidate (genericise first) |
| 5 | Document a Setup-hook example for fetching pinned game data | L1nkZ/rpatchur | Small (docs/example) | Minimal | Medium | candidate (generic example only) |
| 6 | Release packaging: Flatpak/AppImage for Linux, dmg for macOS | kindraywind/rustnarok-client | ~140 lines CI/packaging | Medium (not tested with GRF) | Medium–low | candidate (issue first) |
| 7 | Refresh Cargo.lock to latest compatible versions | kindraywind/rustnarok-client | Lockfile | Minimal | Low–medium (low value) | weak candidate |
| 8 | Bump wgpu 30 → 31 (TextureDescriptor field) | kindraywind/rustnarok-client | Small, to do | Medium | Medium | **done upstream** — wgpu 31.0.1 merged upstream 2026-12-29 (PR #1637); integrated into friheim-client 77462b2 |
| 9 | Port launcher GUI from web-view 0.7 to wry/tao (WebKitGTK 4.1) | L1nkZ/rpatchur | Large (ui.rs rewrite) | Medium | Medium | candidate (de-brand first; after #3) |
| 10 | Key near-magenta map textures at 16-bit precision | kindraywind/rustnarok-client | ~18 lines, 1 file | Minimal | High | **accepted/merged** — [PR #1638](https://github.com/kindraywind/rustnarok-client/pull/1638) merged upstream 2026-12-29; integrated back into friheim-client 77462b2 |


---

## 1. Fix build on current Rust: disambiguate `advisory_lock::AdvisoryFileLock::try_lock`

- **Upstream:** `L1nkZ/rpatchur`
- **Problem:** on current Rust, `std::fs::File::try_lock` (stabilised after
  the 2021 code) shadows the `AdvisoryFileLock` trait method; the call
  `lock_file.try_lock(FileLockMode::Exclusive)` no longer compiles (E0061).
  Confirmed building the launcher in an Ubuntu 22.04 container with current
  Rust stable (2026-12-25).
- **Our patch:** qualify the calls in `rpatchur/src/patcher/core.rs`:
  `<_ as advisory_lock::AdvisoryFileLock>::try_lock(&lock_file, …)` and the
  same for `unlock` (3 sites, lines 86/122/170 in the local copy).
- **Size/risk:** ~3 lines, identical behaviour. Minimal risk.
- **Tests:** workspace compiles and 23/23 tests pass (17 gruf + 6 rpatchur)
  with the patch applied.
- **Status:** prepared on 2026-12-25 — branch `pr/fix-try-lock` (`6ff6179`)
  on upstream `master` `21a5482`, pushed to `admorelli/friheim-launcher`,
  without dragging in dependencies. Real tests in the container (rustc
  1.101.0): 23/23, with a temporary uncommitted openssl/openssl-sys bump
  just so the suite runs (the old pin does not compile against current
  OpenSSL — declared in the PR text). No upstream duplicate (verified
  2026-12-25).
- **Next step:** wait for maintainer review on PR #49; answer with Allan's
  approval, keeping the AI-assistance disclosure.

## 2. gruf: drop nom/bincode/encoding, parse GRF/THOR with manual LE readers

- **Upstream:** `L1nkZ/rpatchur` (crate `gruf`)
- **Problem:** `gruf` depended on stalled/old crates: `nom 5.1`,
  `bincode 1.2`, `encoding 0.2`, `crc 1.8`, `thiserror 1.0`, `serde` derive —
  weight and maintenance risk for simple binary parsers.
- **Our patch:** manual little-endian parsers/serialisation (GRF/THOR format
  unchanged), `encoding_rs 0.8` instead of `encoding`, `crc 3`,
  `thiserror 2`, removal of `nom`/`bincode`/`serde` from `gruf`, edition
  2021, updated dev-deps (`twox-hash 2`, `hex-literal 1`). Confirmed in the
  local `gruf/Cargo.toml`: only `flate2`, `encoding_rs`, `crc`,
  `thiserror` remain.
- **Size/risk:** medium (touches format parsers). Low–medium risk:
  mitigated by fixtures.
- **Tests:** 17 `gruf` tests passing, including GRF 1.02/1.03/2.0 and THOR
  fixtures and CRC/integrity checks; `mkpatch` generates a valid `.thor`
  (recorded smoke test).
- **Status:** prepared on 2026-12-25, after Allan understood and approved
  the preparation (initial pause lifted at 11:22 WET) — branch
  `pr/gruf-drop-nom-bincode-encoding` (`aeea319`) on upstream `master`,
  pushed to the fork. Real tests in the container: 17/17 gruf (GRF/THOR
  fixtures, CRC) + mkpatch compiling. Honest text about the alternative
  (updating nom) in `PR-TEXTS-rpatchur.md`. No upstream duplicate.
- **Next step:** wait for maintainer review on PR #50; if the maintainer
  prefers, split into mechanical bumps vs parser removal.

## 3. Update dependencies: reqwest 0.13 (rustls), clap 4, serde_yaml 0.9, edition 2021

- **Upstream:** `L1nkZ/rpatchur` (`rpatchur` + `mkpatch`)
- **Problem:** direct dependencies from 2021: `reqwest 0.11` (dragged in
  OpenSSL — `openssl-sys 0.9.63` does not even compile against CachyOS's
  OpenSSL 4.1.1; confirmed), `structopt 0.3`/clap 2, `serde_yaml 0.8`,
  `open 1.7`, `flume 0.10`, `simple_logger 1.11`, `tinyfiledialogs 3.3`,
  edition 2018.
- **Our patch:** `reqwest 0.13` with rustls/platform-verifier (OpenSSL leaves
  the graph), `clap 4` derive instead of `structopt`, `serde_yaml 0.9`,
  `open 5`, `flume 0.12`, `simple_logger 5`, `tinyfiledialogs 3.9`,
  `url 2.5`, `scopeguard 1.2`, `walkdir 3`, `httptest 0.16` (dev), edition
  2021, `resolver = "2"` in the workspace. Confirmed in the local
  `Cargo.toml` files. `web-view 0.7.3` was **kept** deliberately: migrating
  to wry/tao (WebKitGTK 4.1) is larger work, assessed and documented, not
  done — it is not part of this PR.
- **Size/risk:** large in lines (Cargo.lock + CLI/YAML API adaptations).
  Medium risk: CLI behaviour must be preserved; config YAML is a
  compatibility surface.
- **Tests:** release build in container OK (`rpatchur` 7.3 MB, `mkpatch`
  1.3 MB), 23/23 tests, including a 200 MiB download via httptest with
  reqwest 0.13. Honest caveat for the description: the GUI still requires
  `libwebkit2gtk-4.0` (does not start natively on current CachyOS) —
  pre-existing, not a regression.
- **Status:** prepared on 2026-12-25 — branch `pr/update-dependencies`
  (`5002c2b`) on top of #1's commit (stacked; without it, it does not
  compile on current Rust), pushed to the fork. Three logical commits,
  each tested in the container with 23/23: (a) reqwest 0.13/rustls +
  open 5 + serde_yaml 0.9, (b) structopt→clap 4, (c) edition 2021/resolver
  2/mechanical bumps. C OpenSSL leaves the graph (openssl-probe remains).
  The text references issue #38 and notes that PR #47 (dependabot openssl)
  becomes obsolete; it offers to split into separate PRs if the maintainer
  prefers. No upstream duplicate.
- **Next step:** wait for maintainer review on PR #51. Expected conflict
  with #2 only in `Cargo.lock`. Note: the Friheim fork has since ported
  the GUI from `web-view` to wry/tao — see candidate #9; that work is not
  in PR #51.

## 4. Add Docker Compose self-hosting example for the rustnarok branch

- **Upstream:** `kindraywind/rathena`, branch `rustnarok`
- **Problem:** the branch ships no ready way to bring up
  login/char/map/web + MariaDB in Linux containers; anyone wanting to test
  with rustnarok-client assembles everything by hand.
- **Our patch:** `docker/Dockerfile.server` (30 lines, Linux x86-64
  binaries, non-root user), `docker/entrypoint.sh` (97 lines), Compose with
  MariaDB 11.4, init SQL from `sql-files`, ports 6900/6121/5121/8888 only on
  `127.0.0.1`. Today it lives in the Friheim umbrella, not in the server
  fork.
- **Size/risk:** ~180 new lines, zero changes to the C++ code. Low risk.
- **Tests:** image built and servers started locally with verified ports
  (2026-12-25); HEALTHCHECK ignored in OCI format (Podman warning) —
  declare it in the description.
- **Status:** candidate **after genericising**: remove Friheim name/defaults
  (`SERVER_NAME=Midgard Pure`, test passwords), parameterise via `.env`.
  Without that it is specific to us and must not go.
- **Next step:** generic version on a fork branch + PR to the `rustnarok`
  branch (not to mainline rAthena, where it does not apply).

## 5. Document a Setup-hook example for fetching pinned game data

- **Upstream:** `L1nkZ/rpatchur`
- **Problem:** rpatchur has a Setup button (`setup.path/arguments`) but no
  example of using it to obtain game data reproducibly (resumable download
  + hash verification + selective extraction).
- **Our patch:** `friheim-fetch-data` crate (~490 lines in 4 modules:
  resumable Range download, MD5/SHA1 pinned in a TOML manifest, selective
  7z extraction) + `examples/friheim/rpatchur.yml` wiring it to Setup.
  Built and tested (3 tests, `--check` with exit 2 on an empty folder,
  native binary OK).
- **Size/risk:** the crate is Friheim-specific (archived iRO manifest, name,
  `game-data/` destination) — do **not** propose the crate upstream. The
  candidate is only a generic example/documentation of the Setup-hook
  pattern.
- **Tests:** those of our tool; the example itself is docs.
- **Status:** weak/medium candidate, only as a generic example with no
  Friheim branding and no data URL.
- **Next step:** decide whether it is worth the effort; alternatively it
  stays ours only, documented in the umbrella.

## 6. Release packaging: Flatpak/AppImage for Linux, dmg for macOS

- **Upstream:** `kindraywind/rustnarok-client`
- **Problem:** upstream releases ship Linux as `.tar.gz` (and Windows/macOS
  zip), friction for Linux/macOS players.
- **Our patch:** release workflow changed in the fork (commit `2713fef`):
  Linux Flatpak + AppImage, Windows zip, macOS `.dmg` with `Friheim.app`;
  Flatpak manifest + `.desktop` in `packaging/`. No game data included.
- **Size/risk:** ~140 lines CI/packaging. Medium risk: **not yet tested end
  to end with a real GRF**, no Windows signing/macOS notarisation; Friheim
  branding everywhere.
- **Tests:** no runtime tests yet — declare that. Upstream is active
  (recent PR #1635), so the quality bar is higher.
- **Status:** candidate **only after** (a) testing Flatpak/AppImage with
  real data and (b) de-branding (parameterisable app-id/names). Before
  that, opening an issue to ask about interest is the right step.
- **Next step:** proposal issue with AI disclosure; PR only with a green
  light and real tests.

## 7. Refresh Cargo.lock to latest compatible versions

- **Upstream:** `kindraywind/rustnarok-client`
- **Problem:** lockfile behind the highest compatible versions.
- **Our patch:** full `cargo update` (70 transitive packages, 321→315
  packages), without touching `Cargo.toml`; release build OK (31.0 MB).
  Only `Cargo.lock` changed locally, not pushed.
- **Size/risk:** lockfile only, minimal risk.
- **Tests:** release build on the PC.
- **Status:** weak candidate — low value for an active upstream that updates
  dependencies itself; it may be noise. Only worth it grouped with
  something substantive or if the upstream lockfile is really old at the
  time.
- **Next step:** probably do not submit on its own.

## 8. Bump wgpu 30 → 31 (TextureDescriptor field) — future

- **Upstream:** `kindraywind/rustnarok-client`
- **Problem:** `wgpu 31.0.1` adds the `texture_binding_view_dimension` field
  to `TextureDescriptor`; the client does not compile (4× E0063 in
  `render.rs`/`world.rs`, confirmed 2026-12-25). Reverted to wgpu 30 on our
  side.
- **Patch:** does not exist yet — it is future adaptation work at the 4
  sites. Likewise `objc2`/`objc2-app-kit`/`objc2-foundation` (macOS-only,
  aligned with winit 0.30.13; bump declined as not verifiable on Linux).
- **Status:** future. If we do the wgpu 31 bump ourselves, it is a genuine
  PR, welcome in principle; until then, at most an issue recording the
  blocker with the exact error.
- **Next step:** none now; reassess once the client is running with real
  data.


## 9. Port launcher GUI from web-view 0.7 to wry/tao (WebKitGTK 4.1)

- **Upstream:** `L1nkZ/rpatchur`
- **Problem:** `web-view 0.7.3` needs `libwebkit2gtk-4.0`, absent from
  current CachyOS and from GNOME runtimes >= 42 (they ship
  webkit2gtk-4.1 only), so the GUI does not start natively on a current
  Linux desktop. Recorded 2026-12-25 while packaging the launcher as a
  Flatpak.
- **Our patch:** fork commit `a7d404c` ports the GUI to wry 0.58 / tao
  0.38 (webkit2gtk-4.1/libsoup-3), keeping the JS bridge
  (`external.invoke`) via an initialization script. That commit also
  embeds the Friheim page, which must be stripped for upstream.
- **Size/risk:** large (`rpatchur/src/ui.rs` rewrite, ~500 lines
  changed). Medium risk: window/bridge behaviour must be preserved on
  Windows/macOS too, which we cannot test here.
- **Tests:** in the fork, workspace tests passed and the Flatpak build
  was proven in the sandbox (ldd clean on webkit2gtk-4.1, GUI page
  served); no Windows/macOS test — declare that.
- **Status:** candidate, after PR #51 (#3) lands, since it builds on the
  updated dependencies. Needs a de-branded branch on upstream master.
- **Next step:** Allan's approval before preparing the branch; consider
  an issue first to check maintainer interest.

## 10. Key near-magenta map textures at 16-bit precision

- **Upstream:** `kindraywind/rustnarok-client`
- **Problem:** some map textures use near-magenta (`#FE00FE`, seen on the
  Payon brushwood fence) instead of exact `#FF00FF`, so the exact
  colour key leaves them magenta in game. Found 2026-12-25.
- **Our patch:** fork commit `4082877` (`src/world.rs`, +11/-7): key any
  texel that is magenta at A1R5G5B5 precision (r,b >= 248, g <= 7).
- **Size/risk:** ~18 lines, one file. Minimal risk; threshold matches
  the 16-bit source format.
- **Tests:** verified visually in game on the Payon fence texture
  (2026-12-25); `cargo test` passed for the extracted patch.
- **Status:** **accepted/merged** — [PR #1638](https://github.com/kindraywind/rustnarok-client/pull/1638)
  merged into upstream main on 2026-12-29 and integrated back into
  friheim-client (77462b2, with the upstream wgpu 31 bump).

---

## Not candidates — stays Friheim-only

| Item | Why |
|---|---|
| Friheim name/brand, `clientinfo.xml` for Midgard Pure, banner/assets | Our identity, no upstream value |
| Modern Auction House / Market UI / UI SDK (plugins) | Friheim design, still in TODO; authoritative server is our decision |
| Teleporter with unlock | Friheim gameplay rule |
| Economic model (credits, anti-P2W, anti-abuse) | Friheim server decisions |
| `friheim-fetch-data` as a crate + archived iRO manifest (archive.org, pinned hashes) | Specific: source/version chosen by us; only the generic pattern is a candidate (#5) |
| `versions.lock.json`, `setup.sh`/`verify-versions.sh`, checklist, AGENTS.md with Friheim rules | Orchestration of our forks |
| Local test account, `.env` with passwords, `s1`/`p1` defaults | Never leaves the local machine |
| Translation (`ROenglishRE`) and tools (`ro-toolkit`) | No changes of ours so far — nothing to propose; if we ever fix strings/tools, it enters this list |
| Removal of the server release / self-hosting via git | Friheim distribution decision, not an upstream patch |

## Method and limits of this list

- Confirmed by direct reading: local `Cargo.toml` vs clean upstream
  (launcher/gruf/mkpatch), `try_lock`/`unlock` calls in `core.rs`,
  `friheim-fetch-data` structure, packaging workflow in the fork clone,
  Docker/Compose file sizes in the umbrella.
- Builds/tests cited come from `PROGRESS.md` of 2026-12-25 (client release
  OK; launcher 23/23; fetch-data 3 tests); they were not re-run for this
  list.
- Duplicates checked on 2026-12-25 for rpatchur: nothing equivalent to
  #1–3 (open PR #47 dependabot openssl and issue #38 libssl are related,
  referenced in #3's text). For the remaining items, check before
  submitting.
- Acceptance probabilities are estimates from each upstream's
  activity/size, not facts.

## Official rAthena selective cherry-picks (2027-01-01)

Allan approved processing official rAthena code on his PC. From
`rathena/rathena master` (29 commits past our merge-base), 21 were
cherry-picked into `friheim-server` (462f0134e..b732bd4df): packet
length check, captcha/console crash fixes, EXP corrections, skill
fixes, ZC_UI_ACTION struct, and low-risk script fixes. Intentionally
skipped: DNSBL move + reference cleanups (gateway is the edge;
backends only see the gateway IP), CI runner/action updates, GCC CI
fix, and duplicate-include cleanup. Friheim is therefore 8 commits
behind official master by decision, not by drift; re-check this list
before the next selective sync instead of merging wholesale.
