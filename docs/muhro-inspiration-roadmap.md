# MuhRO as inspiration for Friheim — comparison and roadmap

Status: research note and proposed roadmap, 2026-12-27. Allan asked to use
MuhRO as inspiration for Friheim. This document records what is worth
learning from it, what Friheim already does differently or better, and
what should not be copied.

Guardrails:

- Inspiration means product patterns and player-experience lessons only.
  No MuhRO code, scripts, maps, text, names, artwork or other assets are
  copied into Friheim.
- Friheim rules win every conflict: free, no pay-to-win, real money only
  for cosmetics, earned credits only from gameplay, fixed rate per realm,
  server-authoritative state, English-first product text.
- Realm flow still applies: base features land in Pure and merge to Swift
  and Storm; mid/high-only features land in Swift and merge to Storm;
  high-only features land in Storm only.

## Executive take

MuhRO's strength is not one feature. It is a complete loop around the
game:

1. **Guidance** — a wiki used as a handbook, item/monster databases, a
   build planner, in-game boards and NPC hubs that answer "where do I go
   and what do I do next?" without leaving the ecosystem.
2. **Services in one place** — Main Office and Artisan Quarter concentrate
   job change, reset, healer, warper, storage, stylist, refining,
   enchanting, recycling and testing dummies.
3. **A reason to log in today** — Happy Hours, hourly/seasonal events,
   Daily Hunts, attendance, Guild Bingo and a visible event calendar.
4. **Market transparency** — vending/buying views, sales history, daily
   and hourly trends, and a public MarketDB/Game DB API plus a scoped
   private account API.
5. **Client comfort** — the beta client adds WASD, gamepad/touch, camera
   modes, themes, searchable settings, swap sets and turbo/smart-cast.

Friheim is already stronger where it chose to be different: three fixed
pace realms instead of one 50x server, a graphical multi-currency
Auction House in game/panel/launcher instead of alt vending, earned and
cosmetic credits kept apart, a TLS gateway with single-use tickets,
blue/green deploys, and a native Rust client/launcher with signed
patches. The gaps are mostly **guidance, hubs, event cadence, panel data
depth, build tools, cosmetics depth and endgame content breadth** — not
the economic core.

## Comparison

| Area | MuhRO today | Friheim today | Verdict |
|---|---|---|---|
| Pace | One Renewal server, 50x base/job, player-set lower rates, cap 285/65, Chapter 2 | Pure 3x, Swift 10x, Storm 50x, fixed per realm, PACKETVER 20250402 | Keep Friheim model; content breadth is the gap, not rates |
| Guidance | Handbook wiki, item/monster DB, build planner, boards, hubs | Site/devlog, panel, Eden/warper, news; no handbook or planner | **Adopt pattern**: Friheim handbook + planner |
| Service hubs | Main Office (3 floors), Artisan Quarter districts, Neustadt events town | NPCs spread in Prontera/Izlude/Eden; stock services live | **Adopt pattern**: one Friheim hall + workshop grouping |
| Market | Vending map, buying stores, autotrade, 3% fee, master bank, MarketDB trends/API | Graphical AH everywhere, buy orders, claims, multi-currency escrow, 5% tax | Keep AH; **adopt transparency**: trends + public/private API |
| Currencies | Zeny, Muh Coins → cash points, Gold Coins, badges/tokens, Fashion Points | Zeny, episode coins/tokens, Blessings, barter, earned credits, cosmetic credits | Friheim model is cleaner; add sinks/sources and issuance |
| Monetisation | Donation shop mostly costumes; vote/referral/booster points; costume enchants add effects | Real money only cosmetics; earned credits never sold | **Reject** vote/booster power paths and stat costume enchants |
| Events | Happy Hour 6x/day, hourly minigames, seasonal, Daily Hunts, Guild Bingo, attendance | Hunting Missions Swift/Storm, Discord bridge, no event calendar/cadence yet | **Adopt cadence**, tuned per realm and credit caps |
| Client | Classic + Korangar-based beta: WASD/gamepad/touch, cameras, themes, turbo | rustnarok fork: lockstep slider, target snap, AH window, skin, panel state | **Adopt comfort list** selectively; turbo needs a policy decision |
| Panel | Master account, storages/bank, market views/history, DBs, private API | Global account, characters, AH, credits/allowance, news | **Adopt data depth**: search, history, DB, scoped API |
| Progression help | Build Manager, dummies/DPS, Battlestats, pity refining/grading, recyclers | Reset/platinum/card remover live; no build manager, dummy or pity | **Adopt** build/dummy; pity only with realm tuning |
| Cosmetics | Stylist recolor, costume conversion/enchants, Fashion Points, eggs | Stylist stock, cosmetic credits exist, catalogue/issuance missing | **Adopt depth** without stats: recolor, conversion, catalogue |
| Operations | Weekly patch notes, event planner, content/bug rewards, MarketDB snapshots | Devlog/news, blue/green, daily git sync, Discord bridge | **Adopt rhythm**: calendar, patch-note cadence, rewards |

## What to learn, area by area

### QoL and guidance

- **One obvious home.** MuhRO players type one command to reach almost
  every service. Friheim should group its live stock services into a
  Friheim Hall (job, reset, platinum, breeder, stylist, card remover,
  healer, warper, storage, AH broker, Eden officer) and a Workshop
  grouping (refine/grade/enchant/reform/recycle/brew NPCs that already
  exist in stock content), first by arranging NPCs on existing maps.
  A custom map is a later cosmetic project, not a prerequisite.
- **"What do I do at my level?"** Boards and the handbook answer this.
  Friheim already designed a level-aware panel/launcher card and a
  rotation idea; MuhRO proves the demand. Ship the guidance surface
  before more content: today's rotation, Eden/hunting status, instance
  cooldowns and next gear step, in launcher, panel and an in-game NPC.
- **Build Manager + dummies.** Saving stat/skill builds and testing DPS
  on dummies removes fear of experimenting. Friheim has reset NPCs but
  no saved builds, dummy or battle-stats view. This is high value on
  Swift/Storm and harmless on Pure if costs stay realm-priced.
- **Small commands compound.** `@lastwarp`, storage dump/get-all,
  custom shortcut macros and `@eventinfo` are the kind of friction
  removers players feel daily. Friheim's informative command set is a
  good base; add last-warp and storage helpers with server validation.

### Economy

- **Transparency beats vending.** MuhRO's market views, sales history
  and trend datasets make prices legible. Friheim's AH should publish
  the same class of data from its own escrow: current listings/orders,
  last sales, daily/hourly trends per currency, and a public read API
  with snapshots/ETag so tools never query the game DB. A scoped,
  read-only private API (characters, inventories, storages, AH) mirrors
  the panel without sharing credentials.
- **Sinks and recycling.** Recycler, card exchanger, box creation for
  heavy stackables and a para-market for daily consumables keep trash
  items and zeny moving. Friheim equivalents fit the AH currencies:
  recycle gear into episode tokens, exchange surplus cards, box heavy
  materials for AH listing, and sell plain consumables for zeny.
- **Pity, carefully.** MuhRO softens refine/grade RNG with per-character
  pity. On Pure that changes vanilla economics; on Swift/Storm a capped,
  transparent pity is a retention tool. Proposal: no pity on Pure,
  modest pity on Swift, stronger on Storm, always shown in the UI.
- **Zeny from every kill** helps MuhRO newbies but inflates a 3x realm.
  Friheim should instead fund the start through Eden/tutorial rewards
  and hunting payouts, already realm-scaled.

### Events and retention

- **Happy Hour pattern, Friheim tuning.** Rotating maps with a mutator,
  milestones and party-shared progress create appointments. Friheim
  version: rotation by level band, bonus inside the existing EXP/drop
  caps, no card bonus on Pure, earned-credit payout weighted by
  difficulty and capped weekly. Visibility in launcher/panel/NPC and
  Discord is part of the feature, not an afterthought.
- **Daily Hunts + boards** already partly exist via Hunting Missions.
  Extend to Pure with original rewards, unify boards, and show limits
  and resets honestly in the panel.
- **Guild commissions** inspired by Guild Bingo: a guild tablet filled
  by donating listed gear, with a new-player gear pool. Friheim version
  rewards cosmetics/earned credits and bound starter gear, never power
  that skips progression, with per-account qualification to stop alts.
- **Attendance and seasonal events** should pay earned credits/cosmetics
  inside the same weekly cap, so logging in helps without becoming a
  second job. Seasonal events are also the natural cosmetic catalogue.
- **Content/bug rewards** (guides, videos, verified bug reports) paid in
  cosmetic credits build the handbook Friheim lacks.

### Client

- Adopt selectively from the beta-client comfort list: searchable
  settings, pickup feed, buff timers, themes/opacity, equipment swap
  sets, WASD/gamepad as optional input, camera presets. Each is a
  client presentation feature; the server stays authoritative.
- **Turbo/smart-cast is a policy decision, not just QoL.** MuhRO ships
  10 ms turbo and at-mouse casting. Friheim's anti-abuse stance should
  distinguish holding a key to repeat within server timing (input
  buffering, accessibility) from automation that aims or plays for the
  player. Recommendation: server-timing input buffer + hold-to-repeat,
  no at-mouse auto-aim, same for everyone, documented in the rules.
- LGP/gutterline/deadcell overlays remain optional and unapproved;
  MuhRO shipping them does not settle Friheim's PvP/WoE fairness call.

### Panel and site

- **Search everything you own**: characters, inventories, carts and
  storages across the global account, per realm, from the panel.
- **AH history and trends** in panel/launcher, plus price alerts.
- **Item/monster handbook** generated from Friheim's own server data,
  with drops/spawns/shops, without redistributing Gravity assets.
- **Build planner** sharing the same data as the in-game Build Manager.
- **Event calendar** with server time, next Happy Hour/rotation, WoE and
  seasonal windows, mirrored to Discord through the existing bridge.

### Content and progression

- MuhRO's Chapter 2 / Biosphere depth is years of content work. Friheim's
  near-term gap is smaller: audit which Renewal instances/episodes the
  pinned data and rAthena scripts actually support, fill the missing
  instance list from the forum research, and guide players through what
  exists before chasing the newest episode.
- Episode clear tickets and fast modes respect returning players.
  Friheim version: account-wide story completion flags with alt
  catch-up that grants access, not gear or EXP.

## Explicitly not copying

- Vote-for-points, Discord-booster points and referral power rewards:
  they convert outside attention into in-game advantage.
- Costume enchants or fashion systems that add combat stats.
- Alt vending/autotrade and merchant-account farming; the AH replaces it.
- Donation-shop ambiguity: anything purchasable with real money stays
  cosmetic-only and labelled as such.
- Player-set EXP rates; Friheim rates are fixed per realm.
- MuhRO names, maps, NPCs, text, art, scripts or client code. Korangar
  itself is MIT-licensed upstream, but Friheim stays on rustnarok; any
  future Korangar evaluation is a separate decision with its own audit.

## Proposed roadmap

### P0 — guidance and legibility (next)

1. Friheim Hall + Workshop NPC grouping on existing maps, `@go` aliases,
   `@lastwarp`, storage helpers, `@eventinfo`.
2. Level-aware guidance card in launcher/panel/NPC: rotation, Eden,
   hunting, cooldowns, next step.
3. AH market transparency: last sales, trends, public snapshot API,
   panel history/alerts.
4. Training dummy with DPS + battle-stats view; Build Manager v1
   (save/apply stat+skill builds, realm-priced).

### P1 — cadence and economy depth

5. Rotation/Happy-Hour equivalent with mutators, milestones, party
   progress, earned-credit payout inside caps; event calendar +
   Discord announcements.
6. Daily Hunts on all realms with unified boards and panel tracking;
   attendance/seasonal rewards in earned/cosmetic credits.
7. Recycler, card exchanger, material boxing, consumables market;
   credit issuance from content weighted by difficulty/time.
8. Panel search across characters/storages; scoped private read API;
   handbook item/monster pages from Friheim data.

### P2 — comfort and cosmetics

9. Client: searchable settings, pickup feed, buff timers, themes,
   swap sets, optional WASD/gamepad, camera presets; input-buffer
   policy implemented and documented.
10. Cosmetics: recolor stylist, costume conversion, seasonal catalogue
    priced in cosmetic credits, content/bug reward programme.
11. Guild commissions with new-player gear pool; build planner on site.

### P3 — content breadth

12. Instance/episode audit and fill-in, alt story catch-up, fast modes
    after first clear, then evaluate newer episode content against the
    data pin. Pity refining/grading on Swift/Storm only, if P0–P1
    economy data says RNG churn is hurting retention.

## Ownership sketch

| Work | Repo | Layer |
|---|---|---|
| Hall/workshop NPCs, hunts, rotation, guild commissions, recyclers | friheim-server | BLL authoritative, NPC presentation |
| AH trends/snapshots, private API, handbook data, calendar | friheim-api | BLL + DML snapshots, never site→DB |
| Panel search/history/alerts, handbook, planner, calendar UI | friheim-site | Presentation |
| Guidance card, event view, AH trends in launcher | friheim-launcher | Presentation, session stays in Rust |
| Settings search, pickup feed, buff timers, themes, swap sets, input | friheim-client (+ ui-sdk/market-ui) | Presentation intents only |
| Roadmap, lock, design rules | friheim umbrella | Docs |

## Success measures

- New character reaches first Eden gear and first AH listing without
  asking in chat; guidance card click-through and completion.
- Daily/weekly active accounts per realm, rotation participation,
  party share of rotation kills, credit issuance vs weekly cap.
- AH liquidity: listings/orders per currency, time-to-sale, trend API
  use; zeny sink/source balance per realm.
- Retention D7/D28 by realm, especially Pure at 3x.

## Decisions for Allan

1. Turbo policy: input buffer + hold-to-repeat only, or MuhRO-style
   turbo/smart-cast as well?
2. Pity refining/grading: Swift/Storm only as proposed, all realms, or
   never?
3. Happy-Hour bonus: inside existing caps with no Pure card bonus, or a
   stronger event bonus on Swift/Storm?
4. Guild commissions reward: cosmetics/earned credits + bound starter
   gear only, as proposed?
5. Handbook/planner priority versus instance fill-in for the next
   content block?

## Sources (read 2026-12-27)

- MuhRO overview and feature summary:
  https://wiki.muhro.eu/index.php?title=Overview&oldid=54461
- Main Office services:
  https://wiki.muhro.eu/Main_Office
- Market Place and master bank:
  https://wiki.muhro.eu/Market_Place
- MarketDB / Game DB / private account API:
  https://wiki.muhro.eu/MarketDB_API
- Master account, bank, storages, homepage features:
  https://wiki.muhro.eu/Master_Account
- Happy Hour:
  https://wiki.muhro.eu/Happy_Hour
- Events:
  https://wiki.muhro.eu/index.php?title=Events&direction=prev&oldid=54222
- Refinement pity:
  https://wiki.muhro.eu/Refinement
- Beta client:
  https://wiki.muhro.eu/MuhRO_Beta_Client
- Patch notes #252 (Artisan Quarter), #258, #259 (Guild Bingo,
  Biosphere), #262, #263, #264:
  https://dis.muhro.eu/t/patch-notes-252-06-november-2026/5732
  https://dis.muhro.eu/t/patch-notes-258-28-november-2026/5959
  http://dis.muhro.eu/t/patch-notes-259-4-december-2026/6019
  http://dis.muhro.eu/t/patch-notes-262-11-december-2026/6122
  https://dis.muhro.eu/t/patch-notes-263-18-december-2026/6160
  https://dis.muhro.eu/t/patch-notes-264-25-december-2026/6272
