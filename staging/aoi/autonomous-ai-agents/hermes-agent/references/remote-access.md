# Remote Access — Control Hermes from iPhone/iPad, Remote Desktop, or Browser

Use when the user shows the mobile app's "Control your Hermes agent from
iPhone or iPad / Add your server" screen, or asks how to reach this machine's
Hermes from another device.

Docs index first: `llms.txt` maps to `/user-guide/features/webapp-auth`
(sign-in gate) and `/user-guide/desktop` (Desktop & Webapp). Do not answer
from memory — behavior around `host` / `public_url` / sign-in is fail-closed
and version-sensitive.

## Diagnose before prescribing (in this order)

```bash
# 1. What the Webapp is serving now
hermes webapp --status
hermes config get webapp

# 2. Whether a sign-in provider can pass the gate
hermes doctor            # look under "Dashboard Sign-in"
# Missing <gateway_home>/webapp/sign-in-registration.json + a public_url set
# means `hermes webapp register` was never run for that URL.

# 3. Private-network path (Tailscale / NetBird)
tailscale serve status   # expect: https://<host>.tail*.ts.net -> proxy http://127.0.0.1:9120
tailscale status         # both the host and the phone must be in the same tailnet
```

## Decision: same-machine proxy vs LAN bind

- **Reverse proxy or tunnel on the SAME machine (Tailscale Serve, Cloudflare
  Tunnel, Caddy, nginx):** keep `webapp.host: 127.0.0.1`, set `webapp.public_url`
  to the `https://` address. The proxy reaches loopback; the sign-in gate
  engages via `public_url`. Do NOT widen to `0.0.0.0` to "help".
- **Direct LAN/Tailscale-IP access (`http://<lan-ip>:9120`) with no proxy:**
  bind `webapp.host: 0.0.0.0` (or the specific IP) AND configure a sign-in
  provider first — a non-loopback bind with no provider fails closed and the
  Webapp stays off (`hermes webapp --status` explains why).
- **Proxy on ANOTHER container/host:** keep `public_url` plus list the proxy's
  exact IP (or bounded CIDR) under `dashboard.trusted_proxies` so
  `X-Forwarded-Proto/For` is trusted. Wildcards and `/0` are rejected.

## Setup recipes (run on the host where the gateway runs)

```bash
# A. Same-machine HTTPS proxy (recommended for iPhone over Tailscale)
hermes auth add nous                       # if not already logged in
hermes webapp register --public-url https://<your-host-address>
hermes gateway restart

# B. Trusted LAN / VPN without a proxy (quickest, no external IdP)
hermes webapp password --username admin    # only on trusted LAN/VPN, never public internet
hermes webapp --host 0.0.0.0
hermes gateway restart

# C. LAN/Tailscale with Nous Portal instead of a password
hermes webapp register --lan
hermes webapp --host 0.0.0.0
hermes gateway restart
```

After (A): `hermes webapp --status` serves at `127.0.0.1:9120` locally and the
public URL through the proxy. After (B)/(C): it serves the LAN/Tailscale IP
directly behind the sign-in gate.

## What to type on the iPhone

- `URL`: the exact `https://` proxy address (recipe A) or
  `http://<tailscale-or-lan-ip>:9120` (recipes B/C).
- `Connection Options`: leave `Default`.
- `Continue`, then sign in with the same provider configured on the host.
- Tailscale/NetBird must be connected on the phone (same tailnet); if
  Continue cannot reach the server, open the URL in Safari first to isolate
  app vs network.
- If the app's server URL field is locked to a bare hostname, do not
  repurpose that hostname's :443 when another local service depends on it
  — use Manual setup to add a new entry with the explicit dashboard port
  (e.g. `https://<host>:8443`) and leave the locked entry alone.
- If the app cannot connect at all but the same URL signs in fine in mobile
  Safari, use Safari + Add to Home Screen as the supported fallback — same
  backend, same sign-in, no app changes needed.

## Build differences & the Hermex setup-prompt flow

- Builds whose `hermes webapp --help` shows no `register` / `password` / `--host` use `hermes dashboard password` instead (writes only an scrypt hash to `dashboard.basic_auth`, also the gateway Webapp sign-in), or Desktop Settings → Web Access. Restart the gateway after either.
- `webapp.public_url` set but no `<gateway_home>/webapp/sign-in-registration.json` means registration never completed — expect HTTP 401 on the public URL until a provider (Nous or password) is configured, not a broken tunnel.
- Hermex iPhone app → "Copy setup prompt" → user pastes it to the agent: run the four read-only diagnostics above, return the URL + username, and set (or reset) the password only via `hermes dashboard password` with the user's approval — never print, invent, or claim to recover a password.

## Pitfalls

- Diagnose with the four read-only commands before changing anything — most
  "Add your server can't connect" cases are a missing `register`/`password`
  step or the phone not being in the tailnet, not a wrong URL.
- Never hand-edit `config.yaml` — use `hermes webapp register`,
  `hermes webapp password`, `hermes webapp --host`, `hermes config set`;
  a stray indent corrupts the file and breaks the live gateway.
- Plain `http://` on another host loses secure-context browser APIs
  (dictation/live voice mic, clipboard/image paste, notifications) — prefer
  the `https://` proxy recipe when the user needs voice or paste.
- One owner per Hermes: everyone who signs in acts as the same identity with
  the same chats, memory, tools, and terminal — never share the URL beyond
  the owner, and give other people their own profile or instance instead.
