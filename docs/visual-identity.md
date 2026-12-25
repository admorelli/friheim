# Friheim — Visual Identity

> Normative document. It governs the launcher, client, site, patch server,
> README/banners and every public Friheim surface. In case of conflict
> between an old page and this document, this document wins.
> Version 1.0 — 2026-12-25. Executable tokens: `friheim-assets/brand/tokens.css`.
> **Approval:** Allan approved the visual identity otherwise on 2026-12-25 14:08 WET ("de resto estou de acordo"). Only the launcher background remains under approval between two variants: A light and B very dark, close to black (previews in `your_files/launcher-fundos-comparacao.png`; tokens in `ro-vanilla/launcher-variants/`). Until Allan chooses, do not change the background served by the patch server.
>
> **Language:** Friheim product and repos are English-first; translations
> are generated later from the English source (Allan, 2026-12-25). This
> document is the English source; conversation with Allan stays pt-PT.


## 1. Concept

**Friheim** = *frjáls* (free, independent, free-born) + *heim*
(home/world). The free home of Midgard: a Renewal server close to kRO,
**free and with no pay-to-win**, where progression is earned by playing and
real money never buys power. The first server is **Midgard Pure**.

Brand personality, in this order:

1. **Free** — no pay-to-win, no tricks, no fine print.
2. **Clean** — direct communication, exact numbers, no visual noise.
3. **Welcoming** — a home, not a shopfront: Nordic warmth, not neon.
4. **Competent** — authoritative server, our own client, serious
   engineering presented without unnecessary jargon.

What the brand is **not**: it is not a visual clone of the official game,
it uses no Gravity art, it does not promise "the best server" and it uses
no private-server marketing superlatives ("1000x", "insane customs", fake
counters).

## 2. Name and logo

- Name: **Friheim**. Server: **Midgard Pure**. Family: **Pure / Swift /
  Storm** (see §5).
- Wordmark: `Friheim` in Inter ExtraBold (800), tracking −2%, with the final
  dot replaced by the **diamond rune** (◆ gold) when there is room:
  `Friheim◆`. The diamond comes from the rune-dots already used in our own
  UI assets and is the brand's only symbol.
- Full lockup: `Friheim — Midgard Pure`, with an em dash and the server name
  in weight 600, secondary text colour.
- Clear space: the height of the "F" on all sides. Minimum wordmark size:
  96 px wide (digital).
- Preferred background: deep Navy (§4). On light backgrounds, wordmark in
  Navy with a gold diamond.

Forbidden uses:

- Recolouring the wordmark outside the palette, applying gradients to the
  text, shadows, outlines or 3D effects.
- Joining the wordmark to official art, sprites or third-party logos.
- Writing "FriHeim", "FRIHEIM" in running text (only in short badges), or
  translating the name.
- Using the diamond as a generic bullet in long lists — it is a signature,
  not decoration.

## 3. Mascot

The mascot is the **original round slime** already drawn in our own UI
assets (teal body, navy eyes, no mouth or a minimal smile). Rules:

- Always our own original art, drawn by code or by hand; never an official
  sprite or a derivative.
- Use: welcome moments, empty states, friendly errors, the client's main
  button. Never on sanction/ban screens or next to prices.
- One mascot per screen at most. It does not speak in marketing bubbles;
  at most one short, useful sentence.

## 4. Palette

Base inherited from the system already in use (banner + our own UI),
formalised:

| Token | Hex | Role |
|---|---|---|
| `--friheim-navy-950` | `#0B1220` | Deepest background (launcher, hero) |
| `--friheim-navy-900` | `#101827` | Main dark background |
| `--friheim-navy-800` | `#1B2A4A` | Brand navy: headers, dark panels, text on light |
| `--friheim-navy-600` | `#17324F` | Raised dark surface, gradient with teal |
| `--friheim-teal-600` | `#0F766E` | Deep teal: gradients, accent backgrounds |
| `--friheim-teal-500` | `#178C8C` | Brand teal: primary accent, links, progress |
| `--friheim-teal-300` | `#5EC8C0` | Accent on dark, bright hover |
| `--friheim-gold-500` | `#D4A020` | Brand gold: diamond, Play, rare highlights |
| `--friheim-gold-400` | `#F59E0B` | Vivid gold: Play hover, gradient |
| `--friheim-gold-200` | `#FDE68A` | Light gold: gradient end, highlighted text on navy |
| `--friheim-blue-500` | `#2E7FC2` | Secondary action blue and in-game UI borders |
| `--friheim-panel` | `#F4F7FB` | Light panel (in-game UI, light cards) |
| `--friheim-border` | `#8FA8C8` | Light panel border |
| `--friheim-text` | `#EAF1FA` | Main text on dark |
| `--friheim-text-muted` | `#A9BCD4` | Secondary text on dark |
| `--friheim-text-dark` | `#1B2A4A` | Main text on light |
| `--friheim-success` | `#2FA36B` | Success, ready, online |
| `--friheim-warning` | `#E0A100` | Warning, attention, maintenance |
| `--friheim-error` | `#D64545` | Error, offline, destructive action |

Usage rules:

- **60/30/10**: ~60% navy/background, ~30% surfaces and text, ~10% accents
  (teal + gold combined). Gold is scarce by design: if everything is gold,
  nothing is.
- Brand gradient (large backgrounds and banner only):
  `linear-gradient(135deg, #101827, #17324F 55%, #0F766E)`.
  Never a gradient on text or small buttons.
- Semantic states are never the only way to communicate (see §11):
  success/warning/error always carry an icon or text.
- Magenta `#FF00FF` is not a brand colour: it is the client's transparency
  key in UI BMPs. It never appears on web/launcher surfaces.

## 5. Family variants

Same navy/teal base; the accent and the declared pace change:

| Server | Pace | Accent | Reading |
|---|---|---|---|
| **Pure** | Vanilla (rate set by Friheim) | Gold `#D4A020` | The original, calm and faithful |
| **Swift** | Mid (rate set by Friheim) | Vivid teal `#5EC8C0` | Fast, light, in motion |
| **Storm** | High (rate set by Friheim) | Electric blue `#2E7FC2` + white | Intense, but still clean |

The variant accent appears in the server badge, in the launcher progress
bar when that server is selected and in the lockup diamond. It never
changes background, typography or components.

## 6. Typography

Free fonts, with no network dependency in the launcher/client (bundle them
or use the system stack):

- **Inter** (OFL) — everything: wordmark, titles, UI, text. Weights 400/600/800.
- Fallback: `system-ui, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif`.
- Mono for hashes/versions/logs: `"JetBrains Mono", ui-monospace, monospace`
  (or system mono), always smaller than the neighbouring text.

Hierarchy (launcher/site; in-game it scales with the client layout):

| Style | Size/weight | Use |
|---|---|---|
| Display | 40–56 px / 800 | Server name, hero |
| H1 | 28 px / 800 | Page title |
| H2 | 20 px / 600 | Sections, cards |
| Body | 15–16 px / 400 | Running text, line-height 1.55 |
| Small | 13 px / 400–600 | Metadata, notes, footers |
| Badge | 11 px / 700, uppercase, tracking +8% | Status, pace, version |

Tabular numbers (`font-variant-numeric: tabular-nums`) in progress, sizes,
rates and counts — dancing numbers are noise.

## 7. Iconography and illustration

- Icons: simple line, 1.8 px stroke, rounded corners, 24 px grid,
  `currentColor`. No emoji as UI icons.
- Illustration: simple original landscapes (layered hills, pines, low sun,
  gold rune-dots), as in the character-select backdrop we generated. Navy→
  teal sky, golden light.
- Photography: do not use. Game captures only from our client, without
  official UI in focus, and never as proof of content we do not run.
- Forbidden: official art, sprites, maps or textures on any public
  surface, even "just to illustrate".

## 8. UI components

Base radius 12 px (cards), 10 px (buttons), 999 px (badges/bars).
Spacing in multiples of 4 px; generous breathing room is part of the brand.

### Play button (primary, one per screen)
- Gold background `#D4A020` → hover `#F59E0B`; navy-950 text, 700, 16–18 px.
- Minimum height 52 px in the launcher; generous width, never squeezed.
- States: normal / hover (brighter) / press (darkens, content moves down
  1 px) / disabled (blue-grey, no gold, with the reason visible beside it).
- Play never competes with another gold button on the same screen.

### Secondary and ghost buttons
- Secondary: navy-600 surface, border `rgba(169,188,212,.35)`, light text.
- Ghost: teal-300 text only, underlined on hover. For Repair, Settings,
  footer links.
- Destructive: error text/background, always with confirmation.

### Progress
- Thin bar (6 px), navy-800 track, teal-500 fill (or the variant accent),
  percentage and speed in tabular numbers.
- Human, specific status text: "Downloading client… 62% · 41 MB/s", never
  just "Loading…".
- Progress error: the bar stops, the message says what failed and the next
  step, a secondary "Try again" button.

### Cards, badges, inputs
- Dark card: navy-800 at 72% over the background, 1 px border
  `rgba(143,168,200,.25)`, 12 px radius, one soft shadow.
- Badge: small pill, translucent accent background, 11 px 700 text.
  E.g. `PURE · RATE SET BY FRIHEIM` (or the exact fixed rate once decided, `PURE · <exact rate>X`), `ONLINE`, `PATCH SERVER LOCAL / TEST`. Never show a rate range or slider to players: the 1–5x / 6–20x / 50–100x bands are internal design ranges; Friheim sets one exact fixed rate per server and players choose a server, not a rate.
- Input: navy-950 background, border colour, focus with a visible 2 px
  teal-500 ring; error with error border + text, never colour alone.

## 9. Launcher

The launcher is the brand's shopfront and has one job: **get the player
playing**. Normative flow:

1. On opening, it checks the manifest/signature by itself and updates
   whatever is missing (client + data in parallel), with visible progress.
2. **Play is the main action** and becomes active as soon as everything is
   ready. There is no main Setup button: setup is what the launcher does,
   not a player task.
3. "Repair / reinstall" and settings live discreetly in the footer or a
   menu, as a ghost action.
4. Server status (online/maintenance), pace and pinned version visible
   without a click, in badges and small text.
5. Errors state the cause and the next step in human language, with
   technical detail collapsed ("Details") for whoever wants it.
6. Window: brand gradient or navy-950 background, at most one central card,
   wordmark at the top, mascot only in welcome/friendly-error moments.

Forbidden anti-patterns in the launcher: white webview error page, visible
placeholder (`example.invalid`), equal-weight buttons competing, test text
without a badge, progress without numbers.

## 10. Client and in-game UI

- Light panels `#F4F7FB` with blue borders `#8FA8C8`, navy headers,
  teal/gold accents — the system already generated in `friheim-assets/ui/`.
- Bitmap button states: `normal`, `over` (brighter), `press` (darker,
  content moves down), `off` (grey), `on` (lit).
- Our own assets are a **functional clone, not a copy**: same layout,
  dimensions and function, original art. With the iRO Dec-25-2026 pin, most
  images already come in the player's data; we generate only what is missing
  (e.g. `cashemotion`) and diverge visually towards Friheim wherever we
  touch — each divergence moves closer to this document's system.
- In-game text: legibility above style; never gold text on a light panel at
  small sizes.

## 11. Accessibility

- Minimum WCAG AA contrast: 4.5:1 normal text, 3:1 large text and
  components. Approved pairs: text `#EAF1FA` on navy-900/800; navy-950 on
  gold; teal-300 on navy-950; navy-800 on panel. Gold `#D4A020` on white
  does **not** pass for text — backgrounds/large icons only.
- Always-visible focus (teal ring), keyboard navigation in the
  launcher/site, click targets ≥ 40 px.
- Colour never alone: status carries text/icon; progress carries a
  percentage.
- Motion: transitions ≤ 200 ms, no looping animations except progress;
  respect `prefers-reduced-motion`.

## 12. Voice and microcopy

- Direct, warm, no beating around the bush and no lecturing tone. English
  is the product language: Friheim product and repos are English-first,
  and translations are generated later from the English source — never a
  mix within the same screen. Conversation with Allan stays pt-PT.
- Say what is happening and what is missing: "Ready to play", "Updating
  the client…", "No connection to the patch server. Check your network and
  try again."
- Exact numbers when they matter (sizes, versions, rates). No "quickly!",
  no manufactured urgency, no fake counters.
- Errors own our part: "The client did not start (incompatible library).
  We are already fixing it." — never blame the player.

## 13. Do / Don't

**Do**
- Single gold Play, teal progress with numbers, pace badges.
- Deep navy background, one card, generous breathing room.
- Original mascot in welcome moments; gold diamond as signature.
- Say "free, no pay-to-win" once, clearly, and prove it in the design.

**Don't**
- White page, placeholder, Setup as the main button.
- Official art, sprites or "screenshots" of content we do not run.
- Gold everywhere, gradient text, neon, emoji as icons.
- Private-server superlatives, false urgency, fine print.

## 14. CSS tokens

Canonical executable source: `friheim-assets/brand/tokens.css`. Summary:

```css
:root{
  --friheim-navy-950:#0B1220; --friheim-navy-900:#101827;
  --friheim-navy-800:#1B2A4A; --friheim-navy-600:#17324F;
  --friheim-teal-600:#0F766E; --friheim-teal-500:#178C8C;
  --friheim-teal-300:#5EC8C0; --friheim-gold-500:#D4A020;
  --friheim-gold-400:#F59E0B; --friheim-gold-200:#FDE68A;
  --friheim-blue-500:#2E7FC2; --friheim-panel:#F4F7FB;
  --friheim-border:#8FA8C8;   --friheim-text:#EAF1FA;
  --friheim-text-muted:#A9BCD4; --friheim-text-dark:#1B2A4A;
  --friheim-success:#2FA36B; --friheim-warning:#E0A100;
  --friheim-error:#D64545;
  --friheim-radius:12px; --friheim-radius-btn:10px;
  --friheim-font:"Inter",system-ui,"Segoe UI",Roboto,Arial,sans-serif;
}
```

Whoever designs a new surface imports the tokens; they do not copy hex by
hand. Changing a token is changing the brand: it is done here and in
`tokens.css`, in the same commit, with Allan's approval.
