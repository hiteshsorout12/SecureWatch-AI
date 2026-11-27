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

cert_file = os.getenv("SSL_CERT_FILE") or os.path.join("ssl", "cert.pem")
key_file = os.getenv("SSL_KEY_FILE") or os.path.join("ssl", "key.pem")

logger.info(f"Using SSL cert: {cert_file}")



socketio.run(
    app,
    host="0.0.0.0",
    port=5000,
    debug=False,
    use_reloader=False,
    allow_unsafe_werkzeug=True,
    ssl_context=(cert_file, key_file)
)