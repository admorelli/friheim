# Friheim — distributed swarm with other people's servers (assessment 2026-12-25)

Allan's question: could other people add their servers to a Friheim
"swarm", offering a better service "for free"? How would a distributed
service work here, and how do we prevent unauthorised changes to those
servers?

Short answer: **yes for distribution and relays, no for authority.**
Volunteers can safely make Friheim faster and cheaper to reach. They
must never be trusted with the state of the game — accounts,
characters, items, zeny, EXP, drops, Auction House escrow. Whoever
controls the hardware can lie about what ran on it; no signature,
checksum or attestation scheme changes that. The whole design below
follows from that one fact.

## 1. What can be distributed safely, and what cannot

Safe to hand to third parties, because every byte is verifiable or
worthless to tamper with:

- **Patch/site/assets mirrors.** Our files only, served against the
  signed manifest (Ed25519 + SHA-256 per file, already the design).
  A mirror that serves altered bytes fails verification in the
  launcher; a mirror that serves nothing is just slow. This is the
  real "free quality" win: regional mirrors cut download time and
  our bandwidth bill to near zero. Never Gravity data — mirrors do
  not change the bring-your-own-data rule.
- **Edge TCP relays.** A relay forwards encrypted-or-plain game TCP
  to the real server and can shorten the path for distant players
  (anycast-style routing, DDoS absorption, stable public IP in front
  of a home PC). It sees traffic metadata and, if the game protocol
  is plaintext, packet contents — but it cannot forge authoritative
  state, because the real server still validates everything. Worst
  case is a relay that drops, delays or snoops; players pick another
  relay, and credentials in transit are the residual risk to design
  around (see §3).
- **Read-only status/read replicas.** Server status, population,
  news, AH *listings* read views: stale or wrong data is a display
  bug, not an economy bug, as long as writes always go to the centre.
- **Test/CI capacity.** Volunteers running the test suite, OpenKore
  gameplay checks or load tests against throwaway databases. Results
  are advisory; we re-run anything that gates a release.

Dangerous on third-party machines, because tampering is profitable
and undetectable in principle:

- **Map/char/login servers holding real characters.** A modified map
  server can duplicate items, mint zeny, grant EXP, favour friends,
  read credentials at login, or quietly log everything. If its word
  is accepted by the centre, the economy and the no-pay-to-win
  promise are gone.
- **The central database, or any write credential to it.** One leaked
  or abused write path compromises every account, not one node.
- **AH escrow/settlement.** Whoever settles trades can steal them.

## 2. Architectures compared

| | A. Distribution/relay swarm | B. Federated realms | C. Distributed map servers, central core | D. Volunteer isolated instances |
|---|---|---|---|---|
| What volunteers run | Patch/site mirrors, TCP relays, status caches | A whole Friheim server (login/char/map/DB) under Friheim rules, own realm | Map servers only; login/char/DB/AH stay central | Swift/Storm/test instances with throwaway or separate state |
| Trust needed | None for integrity (signed bytes); availability only | Total within that realm | High — map server reports drops/EXP/kills | Low if state never merges into Pure |
| Player benefit | Faster downloads, lower latency, DDoS headroom | Regional realms, local community/language | More maps/players per realm, regional map hosting | Cheap capacity for high-rate/test play |
| Cost to us | Coordination, mirror registry, monitoring | Governance, support, brand risk per realm | Major rAthena rework + anti-cheat validation layer | Instance lifecycle, clear labelling |
| Fragmentation | None | High — population, AH, WoE split per realm | None if it worked | Contained if labelled non-Pure |
| Verdict | **Do this** | Only as explicitly separate realms, never merged | **Do not** with volunteers; fine on our own VPSs | Later, optional, clearly fenced |

Notes per option:

**A. Distribution/relay swarm.** The launcher already verifies a
signed manifest, so mirrors are untrusted by design. Relays are the
same shape as the VPS-relay option in `public-exposure.md`, except
the relay is donated: player → nearest relay → real server. Quality
gain is real but bounded — a relay only helps if its path to us is
better than the player's direct path; a bad relay adds latency, so
the launcher/client should measure and fall back to direct. This is
also the only option that is genuinely "free quality": bandwidth and
edge presence are exactly what volunteers have spare.

**B. Federated realms.** Each operator runs a complete server with
its own database and characters, listed in the launcher as e.g.
"Friheim Pure — Lisbon (community realm)". Integrity is that
operator's problem and reputation; our job is rules (fixed rates,
no pay-to-win, booster caps), a signed release they must run to stay
listed, and delisting. Characters/items never transfer between
realms — the moment transfers exist, the weakest realm's economy
infects all of them. This is how many game communities actually
scale, but it splits a small population, which is why Pure-first
argues against launching federated.

**C. Distributed map servers with central core.** Tempting on paper:
rAthena already separates login/char/map, so volunteers could host
some maps while login/char/DB/AH stay ours. In practice the map
server is where the game happens — it decides hits, kills, drops
and EXP, and reports results the char server persists. To make that
safe the centre would have to re-simulate or cryptographically audit
every event, which is a research project, not a config change, and
still leaks player traffic/credentials to the node. On hardware we
rent and control, splitting map servers is normal operations; on
volunteer hardware it is handing out the mint.

**D. Volunteer isolated instances.** Swift/Storm or test instances
whose state is disposable or permanently separate, labelled as such
in the launcher. Cheating there harms only that instance. Useful
later for events, PvP practice or load testing; worthless as a
substitute for a trustworthy Pure.

## 3. Preventing unauthorised changes — what works, and its limit

Layered, in order of value:

1. **Signed everything we ship.** Release images/binaries signed
   (cosign/minisign), signed config and manifest with hashes, pinned
   versions in `versions.lock.json`. The launcher/node verifies
   before running. This proves *origin*: the bytes came from us.
2. **Reproducible builds.** Anyone can rebuild from the public repos
   and compare hashes, so a signed binary cannot quietly differ from
   the public source. This proves the signed bytes match the code
   everyone can read.
3. **Per-node identity and least privilege.** Each node gets its own
   mTLS certificate/keypair, scoped to exactly its role (mirror:
   read our public files; relay: forward to one upstream; realm:
   nothing central at all). No shared secrets, no central DB
   credentials anywhere near a volunteer. Rotation and instant
   revocation when a node misbehaves or disappears.
4. **Sandboxing on the node.** Rootless Podman, read-only filesystem,
   no capabilities, resource limits — protects the *volunteer* from
   our software and limits blast radius if the node is compromised.
5. **Watchdog and telemetry.** Heartbeats with version/config hash,
   uptime and traffic stats, signed by the node key; central
   monitoring alerts on version drift, impossible stats or silence.
   Runtime checksums/self-reporting belong here: useful signals,
   **not proof** — a modified binary can report pristine hashes.
6. **Central validation of anything that matters.** For relays and
   mirrors there is nothing to validate. For any future design where
   a node reports game events, the centre must enforce hard caps and
   plausibility (EXP/zeny/item creation per account per hour, drop
   tables, rate ceilings) and quarantine outliers automatically —
   damage limitation, never full prevention.
7. **Audit and replay.** Append-only central log of listings,
   settlements and admin actions; economy anomalies are investigated
   from records the node cannot rewrite.
8. **Hardware attestation (TPM/SGX/SEV) — mostly a mirage here.**
   Remote attestation can prove a specific measured binary booted on
   specific hardware, but volunteer consumer hardware rarely offers
   it end-to-end, it does not stop the operator reading memory or
   traffic at runtime, and operating it is far beyond our scale.
   Do not sell it as the answer.

**The fundamental limit, stated plainly:** a signature proves where
a binary came from, not that it is what is running, nor that the
operator is honest. Whoever controls the hardware controls memory,
disk, clock and network, and can fork, patch or lie. Therefore the
only sound rule is architectural: *untrusted nodes may move bytes,
never decide state.* Everything above either enforces that rule or
detects its abuse after the fact.

Credential note for relays: if game login traffic crosses a relay in
plaintext, the relay operator can harvest passwords. Mitigations, in
order: keep relays to operators we know during closed testers; prefer
mirrors (no credentials at all) as the public swarm; long-term, an
encrypted client↔server channel (the client is ours) removes the
relay from the trust equation entirely and is the right investment
before public relays.

## 4. Trust, governance and operations

- **Admission:** application, known identity in the community,
  probationary period as mirror-only, promotion to relay by track
  record. Nobody starts trusted.
- **Listing contract:** run signed releases unmodified, fixed rates
  and booster caps, no pay-to-win, no selling items/accounts, log
  retention limits, prompt security updates. Breach = delisting and
  certificate revocation, publicly noted.
- **Privacy/GDPR:** relay/mirror operators see player IPs (and, for
  relays, traffic metadata). That makes them processors of personal
  data: data-processing terms, no logging beyond operations, EU
  hosting preference, and players told which nodes they connect
  through. Realm operators are controllers of their own realm's data
  and must say so.
- **Abuse/DMCA:** a node serving Gravity data or cheating tools is
  delisted immediately; mirrors only ever carry our signed files, so
  a takedown hits one node, not Friheim. The swarm must never become
  a distribution channel for protected data — that rule does not
  bend for volunteers.
- **Incentives without pay-to-win:** public credit, a "node operator"
  badge/title with no stats, early test access, a say in roadmap
  discussions. Never items, zeny, EXP or AH advantages — the moment
  operating a node buys power, nodes become farms.
- **Who pays:** volunteers donate bandwidth/compute; we pay for the
  centre (VPS, domain, backups) and coordination time, which is the
  real cost. Support burden grows with every node: monitoring,
  version drift, "my mirror is down" tickets. Cap the swarm size to
  what we can actually watch.
- **Exit:** a node can leave at any time; players must never lose
  characters because a volunteer quit — another reason state stays
  central or realm-local with clear labelling.

## 5. Recommendation for Friheim

Phase it, in this order:

1. **Now (closed testers):** no swarm. Tailscale testers and the
   local patch server already cover it; add nothing to operate.
2. **Public beta:** volunteer **patch/site mirrors** first — signed
   manifest already makes them safe, and they directly cut download
   pain. Registry in the signed manifest, launcher picks fastest
   healthy mirror, automatic fallback to origin.
3. **After beta, if latency demands it:** a small number of **known-
   operator relays**, ideally after the encrypted client channel, so
   relays move ciphertext. Measure first; a European VPS may make
   relays unnecessary.
4. **Only with real population pressure:** federated realms (B) as
   separate, labelled worlds with no transfers, or volunteer
   Swift/Storm/test instances (D). Revisit with data, not hope.

Never:

- Volunteer map/char/login servers for Pure, or any volunteer write
  access to the central database/AH settlement.
- Character/item/zeny transfers from a less-trusted realm or
  instance into Pure.
- Shared secrets across nodes, or node credentials that outlive
  delisting.
- Mirrors/relays carrying Gravity data, or "temporary" exceptions to
  the signed-manifest rule.
- Promising players that attestation/checksums make volunteer
  servers cheat-proof. They do not.

Decision needed from Allan: accept the rule "untrusted nodes move
bytes, never decide state", with mirrors as the first swarm step at
public beta — or explicitly choose federated realms later knowing
the fragmentation cost.
