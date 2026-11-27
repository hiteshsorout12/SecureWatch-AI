import threading
import requests
import urllib3

from services.logger import get_logger

logger = get_logger("dashboard_notifier")

# This is the one intentional use of verify=False in the app (see the
# comment on the call below for why it's safe here). Without this,
# urllib3 logs an InsecureRequestWarning on every single call - not an
# exception, so the try/except around the request doesn't catch it -
# which was burying real errors in the logs. Scoped to exactly this
# warning class so unrelated/unexpected TLS warnings elsewhere still
# surface normally.
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


def _notify():

    try:

        requests.post(

            "https://127.0.0.1:5000/internal/refresh",

            timeout=1,

            # This is the server calling itself over its own self-signed
            # cert. Unlike a browser, requests has no "click to proceed"
            # option -- it just raises SSLError and, with the bare except
            # below, that used to fail completely silently. verify=False
            # is safe here specifically because this is a loopback call to
            # our own process, not a request to an external/untrusted host.
            verify=False

        )

    except Exception as e:

        # Still non-fatal by design (this is a best-effort live-update
        # ping, not something that should ever block or crash the caller),
        # but at least log it now instead of failing in total silence.
        logger.warning(f"Dashboard refresh notification failed: {e}")


def notify_dashboard():

    threading.Thread(

        target=_notify,

        daemon=True

    ).start()