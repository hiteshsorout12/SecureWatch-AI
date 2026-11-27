import signal
import sys

from agent.command_listener import start_listener
from agent.logger import get_logger
from agent.single_instance import (
    ensure_single_instance,
    release_lock
)

logger = get_logger()

VERSION = "1.0.0"


# -----------------------------------------
# Shutdown Handler
# -----------------------------------------

def shutdown(signum=None, frame=None):

    logger.info("=" * 60)
    logger.info("SecureWatch Agent Shutting Down")
    logger.info("=" * 60)

    release_lock()

    sys.exit(0)


# -----------------------------------------
# Main
# -----------------------------------------

def main():

    try:

        ensure_single_instance()

        logger.info("=" * 60)
        logger.info("SecureWatch Agent Started")
        logger.info(f"Version : {VERSION}")
        logger.info("=" * 60)

        signal.signal(signal.SIGINT, shutdown)
        signal.signal(signal.SIGTERM, shutdown)

        start_listener()

    except KeyboardInterrupt:

        shutdown()

    except Exception:

        logger.exception("Agent Crashed")

        release_lock()

        raise


if __name__ == "__main__":

    main()