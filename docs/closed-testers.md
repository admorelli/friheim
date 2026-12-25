# Friheim — closed testers at zero cost (prepared 2026-12-25)

Decision: closed testers first, zero cost. **Nothing was
applied**: no accounts created, no invites, no ACL/DNS/router/firewall
changed. This document leaves everything ready for the operator to execute
and revoke.

## Recommendation

**Device sharing from the personal tailnet, with a restrictive ACL
applied BEFORE the first invite** — not a separate test tailnet.

Why: the host PC is already on the operator's personal
tailnet together with a restricted admin VM (SSH only). A
separate tailnet would force a second `tailscaled`/account switch on
the same PC, with friction and a risk of dropping administration
access. With device sharing, each tester uses **their own free
Tailscale account**, sees **only** the shared device (never the whole
tailnet, LAN or other devices) and the ACL limits them to the game
ports. Revoking = removing the share, immediate effect.

Non-negotiable condition: Tailscale's default policy is allow-all and
the rules are **additive** — adding a restrictive rule without removing
allow-all restricts nothing. The policy below **replaces** allow-all.

## Exact ACL (grants, current syntax)

Example file: `docs/tailscale-acl-testers.example.json`. Replace
`admin@example.com` and the example tailnet IPs (`100.64.0.1` host,
`100.64.0.2` admin VM) with the real login/IPs before applying.
Do not paste over an existing policy without reviewing what is there:
if custom rules already exist, merge them keeping these principles.

```json
{
  "groups": {
    "group:admins": ["admin@example.com"]
  },
  "hosts": {
    "friheim-pc": "100.64.0.1",
    "admin-vm": "100.64.0.2"
  },
  "grants": [
    {
      "src": ["group:admins"],
      "dst": ["*"],
      "ip": ["*"]
    },
    {
      "src": ["admin-vm"],
      "dst": ["friheim-pc"],
      "ip": ["tcp:22"]
    },
    {
      "src": ["autogroup:shared"],
      "dst": ["friheim-pc"],
      "ip": ["tcp:6900", "tcp:6121", "tcp:5121", "tcp:18767"]
    }
  ],
  "ssh": [
    {
      "action": "accept",
      "src": ["group:admins"],
      "dst": ["autogroup:self"],
      "users": ["autogroup:nonroot", "root"]
    }
  ]
}
```

Reading the policy:

- Operator (`group:admins`): full access to their devices, as today.
- Admin VM: **only** TCP 22 to the PC (restricted SSH).
  Nothing else.
- Testers (`autogroup:shared` = whoever accepted a device share):
  **only** 6900/6121/5121 (game) and 18767 (patch server, our files
  only) on the PC. No 8888 (web/admin), no 22 (SSH), no LAN, no other
  devices, no exit node, no subnet routes.
- Everything else: denied by default.

Notes: if the patch server is not shared in this phase (launcher
delivered with local config), remove `tcp:18767`. Never add
`tcp:18768` (iRO zip test mirror — never share, never expose).

## Server/patch-server binding (ready, not applied)

Today everything listens on `127.0.0.1` only. For testers, publish
**only** on the PC's Tailscale IP — never `0.0.0.0`, never the LAN IP,
never port-forward.

Ready example: `docker-compose.testers.yml.example` (override, not
applied):

```yaml
services:
  server:
    environment:
      PUBLIC_HOST: <friheim-pc-tailnet-ip>
    ports:
      - "<friheim-pc-tailnet-ip>:6900:6900"
      - "<friheim-pc-tailnet-ip>:6121:6121"
      - "<friheim-pc-tailnet-ip>:5121:5121"
      # 8888 stays on 127.0.0.1 only (admin), outside this override
```

And the Podman patch server publishes `<friheim-pc-tailnet-ip>:18767` instead of
`127.0.0.1:18767` (same principle; the :18768 mirror stays localhost
only). The `clientinfo.xml`/overlay served by the patch server must
point at `<friheim-pc-tailnet-ip>:6900`, PACKETVER 20250402, and the testers'
launcher config points the patch server at
`http://<friheim-pc-tailnet-ip>:18767`. The manifest stays signed and with our
files only; iRO data comes from the official/archived source guided by
the launcher, verified by hash — testers do **not** use the local
`test_override`, so their first download is the real one (~4.6 GB).

UFW firewall (defence in depth, operator runs it with sudo):

```bash
sudo ufw allow in on tailscale0 to any port 6900,6121,5121,18767 proto tcp
sudo ufw status numbered
```

Never open these ports on `eth0`/`wlan0`/LAN or on the router.

Verification before the first invite (operator, on the PC and from
outside):

```bash
ss -tlnp | grep -E '6900|6121|5121|8888|18767'   # only 127.0.0.1 and <friheim-pc-tailnet-ip>
# from another LAN device (no Tailscale): must fail/time out
nc -vz <PC-LAN-IP> 6900
# as a tester (separate account): 6900/6121/5121/18767 connect; 22 and 8888 refuse
nc -vz <friheim-pc-tailnet-ip> 6900; nc -vz <friheim-pc-tailnet-ip> 22; nc -vz <friheim-pc-tailnet-ip> 8888
```

Rollback: stop using the override (back to the base 127.0.0.1 compose),
`sudo ufw delete allow in on tailscale0 to any port 6900,6121,5121,18767 proto tcp`,
remove the shares in the Tailscale admin. None of this deletes data.

## Kill-switch and revocation

- **One tester:** Tailscale admin → Machines → <friheim-pc> → Share →
  remove the person. Immediate effect; their game account should also
  be disabled.
- **Everyone, now:** remove all shares, or stop the containers
  (`podman stop friheim-patch-server` + server stack), or restore the
  ACL without the `autogroup:shared` rule. Any of these cuts access in
  seconds.
- **Emergency:** `sudo tailscale down` on the PC cuts everything,
  including the admin VM (use only if the rest fails; the operator reconnects
  locally).

## Guide for the operator (exact steps)

1. DB backup before the first session with testers.
2. Tailscale admin (login.tailscale.com/admin) → Access controls: save
   a copy of the current policy; apply the policy above with your real
   login; confirm no allow-all rule remains (`*` → `*` for everyone).
3. Confirm on the PC: no advertised subnet routes, no exit node,
   MagicDNS as it is (connect by tailnet IP).
4. Apply the tester binding (override + patch server) and the UFW rule
   above; run the `ss`/`nc` verification, including the LAN and 22/8888
   negative tests.
5. Create individual game accounts for each tester, **without GM**,
   password delivered over a secure channel; never share the operator/GM
   account.
6. Machines → <friheim-pc> → Share → invite each tester's email, one at a
   time; the first tester is trusted and serves as ACL proof.
7. Send the tester the guide below + launcher bundle + game
   credentials.
8. During the session: server/patch-server logs visible; at the end, DB
   backup and a note of what was tested.

Checklist before the first invite: ACL applied without allow-all □ ·
binding on Tailscale IP only □ · UFW on tailscale0 only □ · 22/8888
refuse as tester □ · :18768 mirror localhost only □ · accounts without
GM □ · DB backup □ · kill-switch mentally tested □.

## Short guide for the tester (English source, copy and send; pt-PT translation generated later if needed)

> **Friheim — Midgard Pure (closed test)**
>
> 1. Install Tailscale (tailscale.com/download), create a free account
>    and accept the sharing invite we sent you. A shared device should
>    appear; you do not need a VPN for anything else.
> 2. Install the Friheim launcher we sent you (Linux: Flatpak
>    `flatpak install --user Friheim-Launcher.flatpak`, then
>    `flatpak run org.friheim.Launcher`).
> 3. Open the launcher and wait: it checks and downloads the client and
>    the game data from the official source by itself (first time
>    ~4.6 GB, it may take a while). You do not need to hunt for GRFs or
>    separate files.
> 4. When the **Play** button activates, click it and log in with the
>    account we gave you. Create your character and do the tutorial up
>    to Izlude.
> 5. Problems: note the time, take a screenshot and also send us the
>    client log (`logs/client.log` in the launcher folder) and what you
>    were doing. Do not share your account or the invite with anyone.

Account process still manual (the operator creates and delivers); self-service
registration is for the public beta. AppImage/Windows/macOS, when they
exist, enter step 2 with the same flow.

## Risks and what never to do

- Never invite testers into the tailnet as full members; device
  sharing only.
- Never apply the ACL after inviting: sharing with allow-all exposes
  every port on the PC, including SSH and forgotten services.
- Never bind `0.0.0.0`, port-forward on the router, Funnel on the
  personal tailnet, subnet routes or an exit node for testers.
- Never share the :18768 mirror, zip/GRF/System/BGM, the operator/GM
  account, SSH keys, `.env` or the patch-server signing key.
- The host PC becomes reachable on the game ports by whoever is invited:
  keep system/containers updated, accounts without GM, backups.
- Latency/uptime depend on the home connection; this is a test phase,
  not a beta.
