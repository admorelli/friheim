# Launcher authentication and one-time game ticket

Decision (Allan, 2026-12-25): sign-in lives in the launcher, in the
style of MuhRO. MD5 passwords are unacceptable. The game client never
receives or sends a password or an MD5 hash. Cryptography follows
`docs/crypto-and-internal-tls.md`: no MD5 anywhere, SHA-256 minimum
hash, Argon2id password storage, TLS 1.3 transport, including
internal hops in production.

## Flow

```text
launcher --HTTPS (TLS 1.3 in production)--> Friheim API
  password only on this leg; Argon2id verified server-side;
  session cookie stored by the launcher (0600, sandbox), never the password
launcher --session--> POST /api/auth/game-ticket
  API mints a 32-byte random ticket, stores only its SHA-256 hash,
  bound to account + launcher session + requesting IP, 2-minute TTL,
  one active ticket per account (re-issue and logout revoke)
launcher --> client: .friheim-ticket file (0600, deleted by the
  client after reading; never argv, never environment, never logs)
client --> login-server: SSO packet 0x0825 with an EMPTY password
  field and the ticket as the token
login-server: atomic UPDATE ... used_at flip (single use), account
  and IP checked, expiry checked; audit game_ticket_consumed /
  game_ticket_rejected; friheim_ticket_only: yes rejects every
  player password/MD5 packet
```

Production transport for the game channel is the TLS 1.3 gateway in
`docs/encrypted-client-channel.md` (SPKI pinning, AUTH frame, rAthena
ports internal only). The direct local path above is for the closed
local stack; public relays stay forbidden until the client dials the
gateway. The API must be HTTPS in production — the launcher enforces
HTTPS and only allows plain HTTP to loopback for local testing.

## Launcher UI fixes (Allan, 2026-12-25 14:49)

- Two close buttons: the page had its own Exit button next to the
  native window decoration. The page button was removed; the native
  close (keyboard accessible, Wayland/X11/Flatpak-safe) is the only
  one.
- Play not visible: the window was 780x580 non-resizable and the
  actions sat at the end of an overflowing column. The window is now
  780x640, resizable with a 680x560 minimum (old configs are clamped
  up), the content column scrolls internally, and Play lives in a
  fixed footer with a visible reason line (checking / ready /
  blocked / sign-in required).

## Security notes

- The legacy rpatchur `login` handler passed the password as a
  process argument (`-t:<password>`, visible in `ps`). It was
  removed, not kept.
- Password is cleared from the DOM before IPC, sent only to the API,
  never stored, never logged, never passed to the client.
- Session token is stored in `.friheim-session.json` (0600) inside
  the Flatpak sandbox. A system keyring (Secret Service) is the
  production upgrade; the sandbox file is the local-test slice.
- Sign out revokes unused tickets for the account and deletes the
  local session even if the API is unreachable.
- SSO (Google/Discord) will use the browser/device-code flow: the
  launcher never sees an SSO password. An SSO-only account can play
  through the ticket without defining a game password, because the
  client never needs one.
- IP binding: a public address must match exactly. Private/loopback
  addresses are treated as equivalent because local NAT/container
  topologies make the API and login-server see different private
  addresses for the same player; in production the gateway asserts
  identity, so this only covers local/closed-tester setups.
- `X-Forwarded-For`/`CF-Connecting-IP` are only trustworthy behind
  the production proxy; do not expose the API directly with those
  headers honoured.

## Proven locally (2026-12-25)

- Launcher workspace tests 32/32, release build in the Ubuntu 22.04
  container; API tests 18/18; client ticket-packet test passes
  (password field all zero).
- Isolated stack (panel API :18773 + throwaway DB + login-server
  :16910, ticket-only): API login migrated the test account to
  Argon2id and blanked the plain password; ticket issued (43-char
  base64url), re-issue revoked the previous ticket, logout revoked
  unused tickets and later ticket requests returned 401.
- Protocol proof: SSO packet with empty password and ticket was
  accepted and consumed (`game_ticket_consumed` audit); replay,
  plain-password packet and MD5-password packet were all rejected.
- Flatpak bundle rebuilt and reinstalled; inside the sandbox the
  signed patch manifest 2026-12-25.4 verified (Ed25519), the game
  archive verified by SHA-256 only (MD5/SHA-1 removed), the ticket
  client downloaded by hash, `ldd` clean, no GLIBC error.
- Previews at 780x640 and 680x560 show a single native close (page
  has none) and Play always visible in the footer.

## Still pending

- Deploy to the main stack in order: DB backup, panel schema,
  patched login-server, `friheim_ticket_only: yes`, legacy-migration
  flag; rollback is backup + previous image. Not applied silently.
- Client dials the TLS 1.3 gateway (rustls + pin + AUTH frame at the
  three connect points) before any public/relay exposure.
- Production API HTTPS + domain, OAuth apps/secrets for Google and
  Discord SSO, system-keyring session storage, device binding.
- Allan's visual GUI test and light/dark background choice.
