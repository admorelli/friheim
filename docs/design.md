# Friheim — Midgard Pure

Status: concept being clarified and initial implementation, 2026-12-25.

> Language rule (Allan, 2026-12-25): Friheim product and repos are
> English-first; translations are generated later from the English source.

## Promise

A vanilla experience close to kRO, free and with no pay-to-win. Progression is earned by playing; real money never buys power.

Friheim family, by pace: **Pure** (Vanilla, design band 1–5x), **Swift** (Mid, design band 6–20x) and **Storm** (High, design band 50–100x). The first server is **Midgard Pure**.

**Rates are set by Friheim, not chosen by the player** (Allan, 2026-12-25): The ranges are internal design bands for Friheim to choose from: each server's exact XP/drop rate is set by Friheim and fixed for everyone on that server. Players choose a server, never an XP rate — there is no rate slider or per-player rate choice. Until an exact rate is decided, player-facing copy says "rate set by Friheim", not a range.

## Economic model, clarified

- Optional payment, no subscription.
- For financial planning, Allan wants to consider all users as payers.
- Cash-shop credits are earned consistently through content, distributed globally across the game and weighted by difficulty.
- Still to decide: exactly what the optional payment buys; whether credits can buy power items from the old cash shop; tradability of credits and of items bought with credits.
- Recorded recommendation: optional payment only for cosmetics/support and non-competitive convenience; credits earned in game only, account-bound and non-tradable; a weekly cap on effective credits with catch-up, instead of limiting play hours.

## Multi-account: soft anti-abuse

Allan's decision: a soft approach, with a registration form for exceptions, in English only, multiple warnings before progressive temporary bans, ending in a permanent ban for repeated abuse.

Design principles:

- Discourage by design, not by heavy surveillance: account-bound credits, power items bought with credits bound to account/character, generous character slots, shared storage, rewards for real participation and reasonable limits on simultaneous sessions.
- Legitimate exceptions via the English form: household with a shared IP, players in the same lodging, accessibility needs, account recovery and similar cases. Ask only for the minimum data needed.
- Proposed sanction ladder: educational warning, formal warning, temporary credit freeze, short temporary ban, longer temporary ban, permanent ban. Each step with a recorded reason and the possibility of appeal via the English form.
- Punish demonstrated abuse — breaking caps, synchronised farming, systematic transfer to a main account, bots or RMT — not the mere existence of accounts on the same IP.

## Market and alt vending

Allan's decision: a custom Auction House mechanism replaces alt vending.

Recommended design:

- One single storefront per account, accessible in the main cities, with sales and buy orders while the player is offline. This removes the need for parked Merchant characters and secondary vending accounts.
- Listing limit per account, not per character; limited listing duration; listing fee and sales tax in zeny as an economic sink.
- Search by item, cards/enchants, refinement and price; recent price history to reduce scams and manipulation.
- Account-bound items, including power bought with credits, cannot be listed. Credits are neither tradable nor buyable on the market.
- Preserve Merchant identity without recreating alt vending: Merchant skills can reduce fees or increase listings within modest limits, with no exclusive market-access advantage.
- Delivery by mail/account storage, with a transaction log for anti-RMT and anti-duplication auditing.
- A conscious deviation from vanilla: the Auction House is modern QoL; it must be presented as such, not as kRO fidelity.
- Technical status verified on 2026-12-25: the chosen rAthena ships the official legacy Auction System (backend, SQL and NPCs), but disabled by default, with limits of 5 items/bids per character, 1–48 hour duration, a 12,000 zeny/hour fee and a 500M maximum price. The Rust client has no auction window. It is a reusable escrow/mail base, not the modern Auction House above; a custom UI and a model extension for fixed price, buy orders, per-account storefront, stacks and history are needed.

## Teleporter

Allan's decision on 2026-12-26: remove the Friheim-only teleporter and
use the stock rAthena Warper, adapted only for Friheim's locks and costs.

- Towns, the first field map of each field group, the first dungeon map
  of each dungeon group, and Eden Group HQ.
- No guild castles, guild dungeons, instances or special areas.
- Each destination has a required base level. It is usable when either
  the character meets that level or the account has visited the
  destination map; either criterion alone is enough.
- Visit unlocks are account-wide within a realm. Unlocks from the old
  Friheim-only warper are migrated on first use.
- Trips cost zeny by category and required level: towns 600-2,000z,
  fields 400-1,500z, dungeons 900-3,000z, Eden Group HQ 500z.
- Required levels run 1-140 for towns, 1-175 for fields, 5-175 for
  dungeons and 1 for Eden Group HQ.

## Open decisions

1. What the optional payment buys: cosmetics/support, convenience, credits or another advantage.
2. Whether credits buy power from the old cash shop or only cosmetics/convenience.
3. Target episode/mechanics and degree of closeness to current kRO.
4. Rates and progression pace.
5. Client: patched official, rustnarok-client, or both.
6. Weekly credit cap, catch-up and difficulty weighting in expected credits/hour.
7. Server and community language; the exceptions form will be English-only.
   (Product and repos are English-first per Allan, 2026-12-25.)
