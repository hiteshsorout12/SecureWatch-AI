import socket

from agent.logger import get_logger

logger = get_logger()

HOST = "127.0.0.1"
LOCK_PORT = 5056

_lock_socket = None


def ensure_single_instance():

    global _lock_socket

    _lock_socket = socket.socket(
        socket.AF_INET,
        socket.SOCK_STREAM
    )

    try:

        _lock_socket.bind(
            (
                HOST,
                LOCK_PORT
            )
        )

        logger.info(
            "Single Instance Lock Acquired"
        )

    except OSError:

        logger.warning(
            "SecureWatch Agent is already running."
        )

        raise SystemExit(0)


def release_lock():

    global _lock_socket

    if _lock_socket:

        try:
            _lock_socket.close()

        except Exception:
            pass

        _lock_socket = None

        logger.info(
            "Single Instance Lock Released"
        )