# Cryptography and internal TLS — NIST-aligned rule

Decision (Allan, 2026-12-25 15:13–15:14 WET): **no MD5 anywhere;
SHA-256 is the minimum hash.** Internal communication follows the
same NIST recommendations as external communication — TLS 1.3,
approved algorithms, deliberate key management and rotation, no
plaintext "because it is an internal network", no MD5/SHA-1 for any
security decision.

References: NIST SP 800-52r2 (TLS), SP 800-57 (key management),
SP 800-131A (algorithm transitions), FIPS 180-4 (SHA-2), RFC 9106
(Argon2id). Argon2id is not a NIST algorithm; it stays because it is
the modern password-hashing standard (OWASP) and Allan approved it
explicitly. Everything else is NIST-approved or stronger.

## Approved set

| Purpose | Approved | Never |
|---|---|---|
| Hash / integrity | SHA-256, SHA-384, SHA-512 | MD5, SHA-1 |
| Password storage | Argon2id (PHC, OWASP minimums) | plaintext, MD5, SHA-* |
| Signatures | Ed25519 (manifests), ECDSA P-256+ | RSA < 2048, DSA |
| Transport | TLS 1.3 (1.2 only with approved suites, by exception) | plaintext, SSL, TLS ≤ 1.1 |
| Symmetric | AES-GCM, ChaCha20-Poly1305 | DES, 3DES, RC4, ECB |
| Tokens at rest | SHA-256 hash of the token | raw token in DB/logs |
| Random | OS CSPRNG | `rand()`, time-seeded PRNG |

External checksums published by others (e.g. an archive site listing
only MD5/SHA-1) are **not proof**. We pin our own SHA-256, computed
once over a verified copy, and verify against that. Legacy fields
may appear in historical logs only, never in a security decision.

## Audit 2026-12-25 — hops and state

| Hop | Today | Verdict / fix |
|---|---|---|
| Client ↔ gateway | TLS 1.3 + SPKI pinning, proven locally (`docs/encrypted-client-channel.md`) | OK; production integration pending |
| Launcher ↔ API (auth) | HTTPS + Argon2id designed, launcher auth in progress | OK when landed; password never reaches the client |
| Launcher/fetch-data ↔ patch server | HTTP on 127.0.0.1 locally; manifest Ed25519-signed, files SHA-256 | Integrity OK even over HTTP; production must be HTTPS (TLS 1.3) — no plaintext hop |
| fetch-data ↔ official data source | HTTPS; archive verified by pinned SHA-256 only (MD5/SHA-1 removed 2026-12-25) | OK |
| Site ↔ API | HTTP proxy on 127.0.0.1 locally; Pages has no API yet | Production: same-site HTTPS, Secure/httpOnly cookies |
| API listener (Kestrel) | Plain HTTP, bound behind local proxy | Production: TLS 1.3 termination with managed cert, or mTLS from the proxy — never plaintext beyond loopback dev |
| API ↔ MariaDB | MySqlConnector, no SslMode enforced (driver default may fall back) | **Fix:** require `SslMode=VerifyFull` (TLS 1.3, CA + hostname) in production config; fail closed if unset outside the local test stack |
| Gateway ↔ rAthena login/char/map | Plaintext splice on internal network (prototype) | **Fix:** same-host loopback only as interim; production gateway co-located with rAthena or mTLS tunnel; rAthena ports never leave the host |
| rAthena inter-server (login↔char↔map) | Plaintext TCP, shared inter-server password | **Fix:** loopback/container-internal only today; before any multi-host deploy, wrap in WireGuard/mTLS and rotate the inter-server secret per environment |
| rAthena ↔ MariaDB | Plaintext SQL protocol | **Fix:** MariaDB TLS (`require_secure_transport=ON`) + client CA verification, or same-host socket only |
| rAthena web server :8888 | Plain HTTP, internal | Never expose; disable or bind loopback; panel/API is the only web surface |
| Admin/testers (Tailscale) | WireGuard-encrypted, ACL-scoped | OK |
| OpenKore test client | Plaintext, 127.0.0.1 only | Test-only, never against a public server, never with real credentials |

## Key management

- One key per purpose and per node; no shared long-lived secret
  across nodes, environments or people.
- Private keys live in the vault / environment / 0600 files outside
  git and outside container images; only public keys and pins are
  committed or shipped.
- Rotation is rehearsed, not improvised: overlapping pins in the
  signed manifest (gateway SPKI, patch-signing key), dual-accept
  window, then revoke the old key and prove the old one fails.
- Certificates: short-lived where automated (ACME), expiry alerting
  before it bites, private CA only for internal mTLS with the root
  pinned in config — never "accept any cert".
- Compromise = revoke first, investigate second: kill switch per
  node (patch mirror, relay, tester) already in the swarm design.

## Remaining legacy crypto in the rAthena fork (upstream)

Reachable paths are off (`use_MD5_passwords: no`,
`client_hash_check: off`, ticket-only login in progress, NPC scripts
use `md5()` zero times), but the code still exists upstream. Removal
is a deliberate Friheim fork patch, sequenced after the launcher-auth
login work lands to avoid collisions:

1. Login: delete MD5 password modes, client-hash-check and the
   `use_MD5_passwords` config; fail closed on any password path for
   migrated accounts.
2. Script engine: replace `md5()` builtin with `sha256()` (zero NPC
   callers today, verified by grep).
3. Delete `sql-files/tools/convert_passwords.sql`, the MD5 example
   in `conf/readme.md`, `doc/md5_hashcheck.txt`, and the MD5 default
   in `tools/config.pl`.
4. `3rdparty/httplib` digest-auth MD5: disable the feature or update
   vendored httplib; web server stays loopback-only regardless.
5. `md5calc.*` deleted once nothing references it; build + OpenKore
   tutorial proof after the patch.

Transitive `sha1` in the launcher Cargo.lock came from the `zip`
crate's AES feature; fetch-data now builds `zip` with
`default-features = false, features = ["deflate"]` (we never open
encrypted zips), so the lock drops it on next build.
