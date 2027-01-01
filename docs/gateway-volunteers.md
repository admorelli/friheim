# Friheim — volunteer gateways: a few curated gateways, not everyone

Status: strategy / design only. Nothing here is implemented, recruited,
or promised to players. No merge, launch, or public call for volunteers
follows from this document alone; each step needs Allan's explicit
approval.

This narrows `docs/distributed-swarm.md` to one question: if Friheim
ever accepts volunteer-operated **gateways** (the TLS edge that splices
a client session to login/char/map, see `docs/blue-green.md` and
`docs/encrypted-client-channel.md`), how do we do it without handing
strangers the game?

Short answer: **a few curated gateways, never an open swarm.**
Volunteers move encrypted bytes closer to players. They never decide
state, never hold backend credentials, and can be removed from routing
in minutes. If a region does not need a gateway, it does not get one.

## 1. Principles (non-negotiable)

1. **Curated, not open.** No self-service "run a gateway and join the
   list". Friheim invites or accepts a small number of named operators,
   per region, against a demonstrated need. Everyone else is declined;
   an unofficial gateway gets no listing, routing, or title.
2. **Bytes, not state.** A gateway terminates the client TLS channel,
   validates the route ticket, and splices to the realm backend. It
   holds no database access, no char/map authority, no Auction House
   escrow, no account data beyond what one session's ticket and traffic
   metadata unavoidably show. The swarm rule at the edge: *untrusted
   nodes may move bytes, never decide state.*
3. **No power for helping.** Rewards are cosmetic/reputational only
   (title/badge, patch-note credit). Never items, zeny, gameplay
   credits, rates, queue priority affecting gameplay, GM powers, or
   economy-relevant early access. Helping must not buy power, or
   Friheim is pay-to-win with labour instead of money.
4. **Removable by design.** Every volunteer gateway can be drained,
   delisted, and revoked without a client update, realm restart, or
   the operator's cooperation.
5. **Official capacity always exists.** Volunteers optimise on top of
   an official path that works without them. Friheim must be able to
   switch every volunteer gateway off and still run Pure/Swift/Storm,
   perhaps slower. Dependence turns a volunteer into a hostage-taker.
6. **Players can tell.** The launcher shows which gateway a session
   uses (official vs community, region, operator display name) and
   offers a permanent "official only" setting. Hidden third-party
   routing is not acceptable, however good the latency.

## 2. Gateway tiers

| Tier | Who runs it | Listed for | Trust | Purpose |
|---|---|---|---|---|
| **Official** | Friheim infrastructure | All players | Full | Baseline path, fallback everywhere, blue/green edge of record |
| **Community regional** | Named, vetted volunteer | All players in/near the region | Availability + metadata only; zero state trust | Cut latency / add capacity where official routing is measurably poor |
| **Standby** | Vetted volunteer, normally idle or capped very low | Nobody, until activated | Same as community regional | Warm spare for incidents, launches, WoE peaks, official maintenance |
| **Tester** | Volunteer under evaluation, or Friheim test node | Opt-in testers only, never default routing | None | Probation, load tests, new-region trials, protocol changes |

- A gateway is exactly one tier at a time; promotion is a decision,
  not an automatic consequence of uptime.
- Tester gateways never carry a player who did not opt in.
- Standby is kept deliberately under-used and exercised on a schedule
  (§9), so activation is a known quantity, not a paper spare.
- No tier gets backend/DB access. Tiers differ in *exposure*, not
  *privilege*: no volunteer tier may talk to MariaDB, hold
  inter-server secrets, or mint tickets.

## 3. Need before volunteers

A community regional gateway opens only when all of these hold:

- **Measured need:** sustained latency/jitter or capacity data from
  real players in that region showing the official path is materially
  worse — not one speed test, not a forum complaint.
- **A named operator** passing §4, in/near the region, on
  infrastructure that plausibly fixes the measured problem.
- **Headroom to supervise:** someone on the Friheim side owns health
  checks, incident response, and the kill switch for that gateway.
- **Regional cap not reached** (§5). Extra gateways in one region are
  fragmented accountability, not resilience.

If need disappears, the gateway is thanked, rewarded for its service
period, and retired to standby or delisted.

## 4. Opt-in application, requirements, selection, probation

### 4.1 Opt-in only

- Nobody is drafted or listed for asking loudly. When (and only when)
  a region opens, Friheim publishes region, expected capacity, period,
  and how to apply.
- Applying is opt-in and revocable by the applicant at any time,
  including after acceptance, without stigma.
- Players are never required to use a community gateway.

### 4.2 Minimum requirements

- Stable identity known to Friheim (community history, real incident
  contact). Anonymous operators are not curated operators. Public
  listing uses a display name; Friheim holds the real contact privately.
- Static public address or stable hostname, bandwidth for the regional
  cap (§5) with headroom, host able to run the signed gateway image
  unmodified (rootless container, read-only filesystem, resource limits).
- Runs **only** signed Friheim gateway releases, unmodified, updated
  within the §6 window. Custom builds or "small local tweaks" end the
  application.
- Written plain-language agreement: no traffic inspection or logging
  beyond §8's operational minimum, no selling access/priority, no
  in-path advertising, no using the position for in-game advantage,
  prompt incident reporting, immediate compliance with drain/revoke.
- No paying conflict: the operator may play Friheim, but may not sell
  items/accounts/services to Friheim players, run a competing private
  server under the same identity, or accept player payment for routing.

### 4.3 Selection

Comparative and regional, not first-come-first-served:

1. Screen against §4.2; fail = decline with the reason.
2. Score survivors on measured path quality (to the region's players
   and to the Friheim backend), capacity headroom, operational
   maturity, peak-hour availability, and community standing.
3. Pick the best fit for the open slot. Runners-up may be offered
   standby/tester slots, with no promise of promotion.
4. Record the decision and reasons privately; announce only the
   resulting listing (display name, region, tier).

### 4.4 Probation

- Every community/standby operator starts at **tester** tier
  (suggested: at least 2–4 weeks including two weekend peaks),
  carrying only opt-in tester traffic under tight caps.
- Checked: uptime, latency vs official, error/drop rates, update
  timeliness, log hygiene, incident communication, zero attempts to
  exceed caps or inspect traffic.
- Pass = promotion to the tier applied for. Capacity/honesty-neutral
  failure = end without stigma; inspection, tampering, or selling
  access = permanent bar.
- Probation repeats after a serious incident, long absence, or
  infrastructure change (new host, network, or co-operator).

## 5. Caps: region, sessions, bandwidth

Caps are set by Friheim, enforced centrally (routing + ticket
issuance), and not negotiable per operator.

- **Regional cap:** small maximum of community gateways per region
  (suggested start: 1 community + 1 standby per region; raise only
  with measured need and supervision headroom). Official gateways do
  not count against it.
- **Session cap:** maximum concurrent sessions per gateway, set below
  theoretical host capacity, raised in steps as reputation (§6) is
  earned. Enforced at ticket routing; unticketed connections refused,
  so a gateway cannot exceed it by accepting connections directly.
- **Bandwidth cap:** sustained-throughput ceiling sized to the session
  cap with headroom, protecting the operator from surprise bills and
  Friheim from an unmonitored bulk pipe. Patch/mirror traffic is a
  separate role (`docs/distributed-swarm.md`) and does not ride these caps.
- **Share cap:** no single volunteer gateway carries more than a set
  share (suggested: one third) of a realm's concurrent sessions. If it
  would, routing spreads load — or the region needs official capacity,
  not a bigger volunteer.
- Caps are known to the operator and visible in aggregate on the
  region status page, so "why am I routed officially?" has a boring,
  checkable answer.

## 6. Reputation, SLA, and health

### 6.1 Health (measured centrally, not self-reported)

Operator self-reports are advisory; Friheim measures from outside
(runtime checksums are signals, not proof — `docs/distributed-swarm.md` §3).

- Synthetic probes: TLS handshake with pin validation, ticket
  round-trip on a test account, splice to a health endpoint.
- Real-session aggregates: connect success, drop rate, session
  duration distribution, latency percentiles vs the official path.
- Heartbeat with signed release version + config hash; drift from the
  approved release is an incident.
- Clock, certificate-expiry, and capacity-headroom warnings.

### 6.2 SLA (bar for staying listed, not employment)

Volunteers are not employees and Friheim does not buy uptime:

- Availability target in the region's published peak window
  (suggested: ≥ 99% of peak minutes reachable over a rolling month
  for community regional; standby judged on activation tests).
- Updates: security releases within 24 hours, routine within 7 days,
  or the gateway is drained until current.
- Incident ping acknowledged within an agreed peak window;
  unacknowledged incidents auto-drain the gateway without blame.
- Planned maintenance announced in advance, done by draining, never
  by dropping live sessions.

Repeated SLA misses demote tier (community → standby → tester →
delisted). No fines, debt, or public shaming.

### 6.3 Reputation

- Internal, evidence-based record: probation, SLA history, incident
  handling, update timeliness. Gates cap increases and promotion.
- Not a public score or leaderboard; players see tier and region.
- Does not transfer between people or hosts; a new operator on the
  same hardware starts at probation.

## 7. Security model

- **TLS + pinning:** client ↔ gateway is TLS 1.3 with SPKI pinning per
  `docs/crypto-and-internal-tls.md` / `docs/encrypted-client-channel.md`.
  Each gateway has its **own** keypair/certificate; pins rotate through
  the signed manifest with an overlap window. No shared private key —
  one compromise must not impersonate another gateway or the official edge.
- **Tickets, not credentials:** launcher-auth mints a short-lived,
  single-purpose route ticket. The gateway validates it (signature,
  expiry, realm/generation binding) and splices. It never sees the
  account password, never mints tickets, cannot extend authority.
  Replay and cross-realm/cross-generation use are refused.
- **No backend/DB secrets:** no MariaDB credentials, no inter-server
  password, no API write keys, no signing keys. Only secrets: its own
  TLS private key and per-node heartbeat/routing identity, both scoped
  to that node and revocable alone. Backend ports are unreachable from
  a volunteer gateway except through the narrow authenticated splice
  path to the realm it serves.
- **Signed, unmodified releases** in a rootless sandbox (read-only
  filesystem, resource limits). Signatures prove origin, not runtime
  honesty — hence the gateway is trusted with nothing honesty protects.
- **Metadata honesty:** even with TLS, the operator sees connection
  metadata (player IP, timing, volume, realm). That is personal data;
  §8 minimises and discloses it because it cannot be engineered away.
- **Abuse resistance:** per-IP/account rate limits,
  ticket-before-splice, handshake timeouts, central anomaly detection
  (impossible session counts, non-game traffic shapes). Proxying
  non-Friheim traffic ends the listing; these are not general relays.
- **Compromise playbook:** revoke pin/identity, drain and delist,
  rotate anything it could have seen (tickets are short-lived), tell
  affected players plainly what metadata was exposed, re-list only
  after fresh probation on fresh keys.

## 8. Abuse, privacy, revocation

- **Privacy:** operators process player IPs/metadata solely to route
  sessions. Logs are minimal (timestamps, counts, error classes),
  retained briefly (suggested: ≤ 14 days), never sold/shared, never
  enriched with account identity beyond the session ticket. Players
  are told which operator carries their session and that "official
  only" exists. Where GDPR-like law applies, the agreement names the
  operator as processor for this narrow purpose.
- **Player abuse through a gateway** (DDoS attempts, credential
  stuffing, botting) is handled by central account/IP policy; the
  operator reports and enforces caps/rate limits, invents no punishments.
- **Operator abuse** (inspection, excess logging, selling priority,
  favouring players, tampering, in-path advertising) ends the listing
  on first proof. Suspicion triggers drain-first-investigate-second:
  a false drain costs latency; false trust costs player data.
- **Revocation:** Friheim may revoke listing, pins, and node identity
  at any time, with or without cause, effective as fast as routing
  propagates (target: minutes). Operators may withdraw at any time,
  honoured by draining unless safety requires an immediate cut.
- **Symmetry:** a departing operator keeps earned cosmetics for
  completed service and owes nothing further; Friheim owes no
  compensation, traffic, or exclusivity.

## 9. Kill switch, failover, routing

- **Kill switch:** one Friheim-side action per gateway, plus a global
  "all volunteer gateways off": removes it from new routing, revokes
  ticket acceptance, drains live sessions (or cuts them in a security
  incident, with a clear client message). Tested on tester/standby
  gateways on a schedule; an untested kill switch is decoration.
- **Failover:** failed health checks route new sessions to standby (if
  activated) or official, automatically. Live sessions cannot migrate
  mid-splice; the client reconnects on the new path and the
  account-in-game guard (`docs/blue-green.md`) must not lock a player
  out of their own reconnect. Failover gets a status-page note, not
  an emergency announcement.
- **Routing policy:** client measures candidate paths (official always
  among them), respects "official only", caps, and share limits,
  prefers measurably better over merely community, falls back to
  official on any doubt. Aggregate health/routing is public.
- **Blue/green:** volunteer gateways route by ticket generation
  binding, exactly like the official edge; a gateway never pins a
  session to a generation its ticket did not name. Deploy windows are
  a reason to prefer official routing if in doubt.
- **WoE/peaks:** standby activation and temporary cap raises (with
  expiry) are planned in advance. Improvising trust during WoE is how
  incidents happen.

## 10. Rewards: cosmetic title/badge, no power

- **Given:** cosmetic in-game title and/or badge (e.g. "Gateway
  Keeper — <Region>"), launcher/site credit while listed, permanent
  patch-note thank-you for completed service. Per
  `docs/visual-identity.md`; no stats, slots, or effects.
- **Never given:** items, zeny, gameplay credits, rates, drop/EXP
  anything, Auction House advantages, queue priority, GM/moderation
  powers, private player information, or design votes. Suggestions
  are welcome from anyone; the gateway buys none.
- **Keeping it:** active while listed and in good standing; retired
  in good standing keeps a "former" variant or dated credit, so
  honest withdrawal is never punished. Delisting for abuse removes
  it. Honesty is the profitable strategy; abuse is the expensive one.
- **No payment, no employment:** Friheim does not pay operators and
  operators do not charge players. Paid edge capacity, if ever
  needed, is bought as official capacity from a provider — volunteers
  are not converted into contractors by stealth. Reimbursing a
  documented, pre-approved cost is a governance decision (§11), not
  a reward channel.

## 11. Governance and costs

- **Decisions:** Allan (or a named delegate) approves opening a
  region, each listing/promotion/demotion, cap changes, and any
  exception. Exceptions are written with an expiry.
- **Transparency:** public gateway page (tier, region, display name,
  aggregate health); listing changes, player-affecting incidents, and
  retirements get a short public note. Application/reputation records
  stay private.
- **Friheim's costs:** official baseline capacity, monitoring/probes,
  status page, pin/manifest distribution, curation time. A "free"
  gateway costing hours of incident time is not free; §5's caps bound
  that cost.
- **Operators' costs:** their host/bandwidth, within accepted caps.
  Friheim routes around a gateway at cap rather than melting it or
  billing its owner into resentment.
- **Brand/legal:** operators are not Friheim staff, use Friheim marks
  only as the listing credit, and distribute no game data. Session
  traffic only; mirrors stay under `docs/distributed-swarm.md` (signed
  Friheim files only, never Gravity data).

## 12. Pilot phases (each gated)

No phase starts because the previous merely finished; each needs its
exit criteria met and Allan's go-ahead.

- **Phase 0 — paper only (this document).** Decide model, regions,
  cap/SLA numbers, reward design. Exit: Allan approves or shelves it.
- **Phase 1 — tester-only pilot.** One region, one operator (or a
  Friheim node playing the volunteer role), tester tier, opt-in
  testers, tight caps. Prove pinning/rotation, ticket binding, health
  probes, kill switch, drain, failover, log hygiene, status page.
  Exit: pilot report with measured latency vs official and one
  rehearsed drain/revoke.
- **Phase 2 — one community regional gateway.** Promote after
  probation or select per §4; default routing may include it for its
  region, with "official only" shipping in the same release. Exit:
  one month inside SLA, no privacy/security incidents.
- **Phase 3 — standby + second region (only if needed).** Prove
  standby activation under a simulated official outage. Exit:
  failover drill report.
- **Phase 4 — steady state.** Regional caps, periodic re-probation,
  quarterly need review per region, retire gateways whose need passed.
  Growth beyond this is a new decision, not drift.

Out of scope in every phase: volunteer map/char/login servers,
volunteer database access, federated realms, any power-bearing
reward. Those stay governed — mostly refused — by
`docs/distributed-swarm.md`.

## 13. Open decisions for Allan

1. Accept the curated model, or keep gateways official-only for now?
2. Which region, if any, has measured need for a Phase 1 pilot?
3. Cap/SLA numbers: regional cap, starting session cap, share cap,
   probation length, log retention — suggested values or others?
4. Reward wording/look and the retired-in-good-standing variant.
5. Incident delegate besides Allan who can drain/revoke, and contact path.

Until decided, this is strategy on a branch — not a recruitment post,
not a promise, and not merged policy.
