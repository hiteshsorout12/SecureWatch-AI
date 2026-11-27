import json
import socket

from agent.logger import get_logger
from agent.utils.constants import (
    HOST,
    PORT,
    TOKEN,
    SOCKET_TIMEOUT
)

logger = get_logger()


def send_command(command, data=None):

    if data is None:
        data = {}

    payload = {
        "token": TOKEN,
        "command": command,
        "data": data
    }

    try:

        with socket.socket(
            socket.AF_INET,
            socket.SOCK_STREAM
        ) as client:

            client.settimeout(
                SOCKET_TIMEOUT
            )

            client.connect(
                (
                    HOST,
                    PORT
                )
            )

            client.sendall(

                json.dumps(
                    payload
                ).encode("utf-8")

            )

            response = client.recv(
                1024
            ).decode(
                "utf-8"
            )

            logger.info(
                f"Agent Response: {response}"
            )

            return response == "OK"

    except socket.timeout:

        logger.error(
            "Agent connection timed out."
        )

        return False

    except ConnectionRefusedError:

        logger.error(
            "SecureWatch Agent is not running."
        )

        return False

    except Exception:

        logger.exception(
            f"Unable to send command: {command}"
        )

        return False