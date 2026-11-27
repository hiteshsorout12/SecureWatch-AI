import os

from app import app
from socket_manager import socketio

import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

from services.logger import get_logger

logger = get_logger()

logger.info("=" * 60)
logger.info("SecureWatch Production Server")
logger.info("=" * 60)

cert_file = os.getenv("SSL_CERT_FILE") or os.path.join("ssl", "192.168.1.39+2.pem")
key_file = os.getenv("SSL_KEY_FILE") or os.path.join("ssl", "192.168.1.39+2-key.pem")

logger.info(f"Using SSL cert: {cert_file}")

# NOTE on remote access ("access from anywhere" instead of only devices on
# the same Wi-Fi): binding to 0.0.0.0 (below) already makes this server
# reachable from other devices - the piece that was actually missing is
# that this cert used to be hardcoded to one specific LAN IP
# (192.168.1.39), which only your laptop's own network could ever route
# to. That's now read from .env (SSL_CERT_FILE / SSL_KEY_FILE) so it's
# not tied to a specific network anymore, but a cert alone doesn't make a
# private LAN address reachable from the internet - see NETWORK_ACCESS.md
# for the actual options (Cloudflare Tunnel / port forwarding + dynamic
# DNS / your own TURN+reverse proxy setup) - see NETWORK_ACCESS.md.

socketio.run(
    app,
    host="0.0.0.0",
    port=5000,
    debug=False,
    use_reloader=False,
    allow_unsafe_werkzeug=True,
    ssl_context=(cert_file, key_file)
)