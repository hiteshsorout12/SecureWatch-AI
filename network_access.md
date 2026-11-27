# Accessing SecureWatch from outside your home network

There are two separate things that both need to be reachable across
networks: the website itself (dashboard, evidence, login, etc.), and
the live camera/audio stream specifically (which uses WebRTC, a
different, peer-to-peer style connection). They need two different
fixes.

## Live camera/audio (already fixed, no setup needed)

WebRTC previously only had a STUN server configured. STUN helps two
devices on reasonably normal networks find each other, but it commonly
fails when one device is on mobile data or behind a carrier-grade NAT
- exactly the "phone on a different network than the laptop" case.
A TURN server (`webrtc/ice_config.py`) has been added as a fallback
relay for exactly that situation. By default this uses a free public
TURN server, but that shared free tier has proven unreliable in
testing - for anything beyond quick tests, get your own free TURN
credentials (no card required) from a provider like Xirsys or
ExpressTurn, then set in `.env`:
```
TURN_URL=turn:<what they give you>
TURN_USERNAME=<what they give you>
TURN_CREDENTIAL=<what they give you>
```

## The website itself (needs a network/hosting decision - see below)

Your phone and laptop currently have to be on the same Wi-Fi because
nothing exposes your laptop's local address to the wider internet.
That's not something code alone can fix - it's a network/hosting
decision, and it comes down to two real options:

## Option 1: Cloudflare Tunnel (free, fixed URL)

Creates a stable public URL that forwards to your laptop, without
touching your router. Requires a free Cloudflare account and
(ideally) a domain name you control. Not wired into this project -
it's a standalone tool (`cloudflared`) you'd run alongside
`run_all.py`, pointed at `https://localhost:5000`. See
https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/
for their setup guide.

## Option 2: Port forwarding + Dynamic DNS (no third party in the loop)

Forward a port on your home router to your laptop, and use a dynamic
DNS service (e.g. DuckDNS, No-IP) so you have a stable hostname even
though home internet IPs usually change. This is the most "yours" of
the options, but also the most exposed - your laptop is directly
reachable from the internet, so it matters a lot that the login wall
and JWT auth (already in place) are solid, and you should keep the
server and its dependencies patched.

## Which should you pick?

- Want a permanent link, comfortable creating a Cloudflare account: **Cloudflare Tunnel**.
- Comfortable with router configuration and want no middleman: **port forwarding + DDNS**.

Neither is configured for you since both require an account, a
domain, or router access that only you have - both are standard
setups you'd follow their own guides for.