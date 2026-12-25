# Friheim — public exposure, Cloudflare Tunnel style (assessment 2026-12-25)

Request: something like the Cloudflare tunnel for third parties
to connect, without opening the personal tailnet. No accounts created,
no DNS/router/firewall changed.

## The point that decides everything: HTTP ≠ game TCP

- **Patch server is HTTP** → Cloudflare Tunnel solves it well and free.
- **Game is arbitrary TCP** (6900 login, 6121 char, 5121 map, 8888 web) →
  free Cloudflare Tunnel does **not** expose public TCP without software
  on the player: each player would have to run `cloudflared access tcp`
  or the WARP/Zero Trust client. Public TCP/UDP without a client is
  **Spectrum**: Pro/Business only 1 Minecraft/SSH app (RDP on Business);
  arbitrary TCP on our ports is **Enterprise** (paid add-on, 5–10 GB
  included and ~1 USD/GB extra in public references). Out of scale.

## Comparison (prices/limits checked in Dec 2026 sources)

| Option | Patch HTTP | Public game TCP | Cost | Limits/risks |
|---|---|---|---|---|
| Cloudflare Tunnel (named) | Yes, own domain, TLS/WAF/CDN | No without cloudflared/WARP on the player | €0 (all plans; Access free up to 50 users) | Needs an account + domain on Cloudflare; TLS terminates at Cloudflare |
| Cloudflare Quick Tunnel | Yes, temporary trycloudflare.com URL | No | €0, no account | 200 in-flight requests, no SSE, URL changes, no guarantee; testing only |
| Cloudflare Spectrum | Yes | Enterprise only for arbitrary ports | Pro ~20–25 USD/month is not enough; Enterprise by quote + ~1 USD/GB | Expensive for the project's size |
| Tailscale Funnel | Yes, *.ts.net 443/8443/10000 | TCP only on those 3 ports, beta | €0 Personal plan (≤6 users, non-commercial) | No own domain, bandwidth not configurable/published; mixes with the personal tailnet |
| Tailscale sharing+ACL | Private | Private, testers with Tailscale | €0 Personal | Good for closed testers; bad for the public; ACL must limit to 6900/6121/5121(/8888 if needed), never SSH/LAN |
| playit.gg | HTTPS Premium only | Yes, game relay, player installs nothing | Free: 4 ports/2 agents but generic TCP is Premium; Premium ~3 USD/month (announced rise to 5 USD for new) 16 ports, datacenter choice | Third-party relay sees game traffic; latency depends on region; account required |
| ngrok TCP | Yes | Yes | Free €0 with verified card, 1 GB, 5k TCP connections/month, 3 endpoints; Hobbyist 10 USD/month 5 GB; pay-as-you-go 20 USD/month+usage | Small quotas for patch/client; built for dev, not game production |
| European VPS + WireGuard/reverse proxy | Yes (Caddy/Nginx+TLS) | Yes, our ports, our IP | Hetzner entry ~€5.49–5.99/month ex-VAT (2 vCPU/4 GB/40 GB, 20 TB, DE/FI) | We operate it: updates, firewall, backups, anti-abuse; PT→DE/FI latency typically tens of ms, acceptable for RO |
| VPS hosting everything | Yes | Yes | Same, maybe a tier up depending on map-server RAM/CPU | Leaves the home PC; better uptime/IP; same operations |

Latency: patch/downloads benefit from CDN/edge (Cloudflare). RO game
TCP is jitter-sensitive but tolerant of tens of ms; a distant relay
(playit free with no region choice, ngrok) can hurt more than a fixed
European VPS or a PC in PT with a European relay. Measure before
promising: ping/MTR from real testers.

ToS/DMCA: no tunnel legalises distributing Gravity data. The design
stands: patch server with our files only + signed manifest; iRO data
comes from the official/archived source guided by the launcher,
verified by hash. Exposing the game server increases the whole
project's visibility/takedown risk; hosting on a VPS with its own
IP/domain concentrates that risk somewhere switch-off-able without
touching the operator's home/tailnet. Do not use a tunnel to hide the origin
of protected files — we do not serve them, period.

## Phased recommendation

### Phase 1 — closed testers now (cost €0)
- Game: Tailscale device sharing **or** a separate test tailnet, ACL
  only 6900/6121/5121 for the server device; 8888 only if needed;
  SSH/LAN/other devices denied by default. Individual game accounts,
  no GM for testers, DB backups before each session.
- Patch: stays local; testers receive the launcher + instructions. If
  a URL is needed, a temporary Quick Tunnel for the patch server only,
  switched off at the end of the session.
- Do not open Funnel on the personal tailnet as a permanent solution.

### Phase 2 — public beta (cost ~€6–12/month + domain)
- Friheim domain on Cloudflare (DNS) + **named Cloudflare Tunnel** for
  `patch.<domain>` HTTPS (and site), WAF/rate-limit/cache for our files
  only.
- Game TCP on a **European VPS** (Hetzner DE/FI entry) with WireGuard
  back to the PC **only during the transition**; final target is
  server+DB on the VPS, PC out of the path. Firewall: only
  6900/6121/5121 public; 8888 behind Access/VPN or closed; SSH key +
  tailnet only; fail2ban/connection rate-limit; encrypted backups off
  the VPS.
- Administration always on a separate tailnet; never public SSH by
  password.
- Anti-abuse: verified accounts, per-IP/account limits, login logs,
  the already-decided soft policy, documented kill-switch (stop
  containers/VPS).

### Not recommended
- Spectrum Enterprise, ngrok as production, Funnel as the final public
  address, inviting the public into the personal tailnet, port-forward
  on the home router.

## Safe prototype (not executed in this assessment)
Quick Tunnel needs no account, but requires installing `cloudflared`
and exposes the patch server to whoever has the URL. It was not
executed without the operator's decision. Exact step when he approves, on the
PC, patch server only and for minutes:

```bash
cloudflared tunnel --url http://127.0.0.1:18767
# use the printed trycloudflare.com URL; Ctrl+C switches it off and the URL dies
```

Never point Quick Tunnel at the iRO zip test mirror (:18768) or at the
game.

## the operator's decisions
1. Closed testers now or public beta already?
2. Friheim domain: buy/which, and put DNS on Cloudflare?
3. European VPS ~€6/month: approve provider/region (DE vs FI) and
   monthly ceiling?
4. Game server stays on the PC with a VPS relay or migrates to the VPS
   at beta?

## Decision and preparation (2026-12-25 13:53 WET)
the operator chose **closed testers first, zero cost**. Prepared in
`docs/closed-testers.md` (+ `docs/tailscale-acl-testers.json`,
`docker-compose.testers.yml.example`): device sharing with an
`autogroup:shared` ACL for 6900/6121/5121/18767 only, applied before
inviting, binding only on the Tailscale IP, the operator/tester guides,
kill-switch. Nothing applied: no accounts, invites, ACL/DNS/router/
firewall changed.
