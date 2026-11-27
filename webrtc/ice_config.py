import os


def get_ice_servers():
    """Returns the ICE server list (STUN + TURN) as plain dicts, e.g.:
    [{"urls": [...]}, {"urls": [...], "username": "...", "credential": "..."}]

    STUN alone (the previous setup) only helps two peers on ordinary
    home networks find each other. It does NOT reliably work when one
    side is on mobile data or behind a carrier-grade/symmetric NAT -
    exactly the "phone on a different network than the laptop" case -
    because STUN can discover a public address but can't relay traffic
    when a direct path isn't possible. TURN is a relay that always
    works as a fallback, at the cost of routing media through a third
    party server instead of directly between the two devices.

    Defaults to the Open Relay Project's free public TURN server (no
    signup required, shared/rate-limited - fine for a personal
    project, not meant for heavy production use). Set TURN_URL /
    TURN_USERNAME / TURN_CREDENTIAL in .env to use your own TURN
    server instead (self-hosted coturn, Twilio, Xirsys, Metered's paid
    tier, etc.) - see NETWORK_ACCESS.md.
    """

    ice_servers = [
        {
            "urls": [
                "stun:stun.l.google.com:19302",
                "stun:stun1.l.google.com:19302"
            ]
        }
    ]

    turn_url = os.getenv("TURN_URL")
    turn_username = os.getenv("TURN_USERNAME", "openrelayproject")
    turn_credential = os.getenv("TURN_CREDENTIAL", "openrelayproject")

    if turn_url:

        # A custom TURN server was provided - use exactly that, as a
        # single entry.
        ice_servers.append({
            "urls": [turn_url],
            "username": turn_username,
            "credential": turn_credential
        })

    else:

        # Default: Open Relay Project's free public TURN server. All
        # three of their standard endpoints, as SEPARATE entries - not
        # one entry with a multi-item "urls" list. Multi-url entries
        # are valid per the WebRTC spec (a browser will try each one),
        # but aiortc's ICE handling was only ever attempting the
        # first url in the list and silently never falling back to
        # the others - confirmed by SECUREWATCH_DEBUG_WEBRTC=1 logs
        # showing a TURN ALLOCATE request only ever going out to
        # :80/udp (retransmitted 3x, no response), with :443/udp and
        # :443?transport=tcp never attempted at all. Separate entries
        # sidesteps that entirely: aiortc (and the browser) evaluate
        # each ICE server entry independently, so if :80/udp times
        # out, the :443?transport=tcp entry - which looks like
        # ordinary HTTPS traffic and gets through almost any firewall
        # - still gets its own attempt instead of never being reached.
        for turn_url in (
            "turn:openrelay.metered.ca:80",
            "turn:openrelay.metered.ca:443",
            "turn:openrelay.metered.ca:443?transport=tcp"
        ):

            ice_servers.append({
                "urls": [turn_url],
                "username": turn_username,
                "credential": turn_credential
            })

    return ice_servers