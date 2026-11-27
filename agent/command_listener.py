import json
import socket
import threading

from agent.commands.dispatcher import execute
from agent.logger import get_logger
from agent.utils.constants import (
    HOST,
    PORT,
    TOKEN
)

logger = get_logger()


# -----------------------------------------
# Handle Connected Client
# -----------------------------------------

def handle_client(client, addr):

    logger.info(f"Connected: {addr}")

    try:

        raw_data = client.recv(4096)

        if not raw_data:

            logger.warning("Empty request received")

            client.sendall(b"EMPTY")

            return

        logger.info(f"Raw Data: {raw_data}")

        message = json.loads(
            raw_data.decode("utf-8")
        )

        logger.info(f"Message: {message}")

        # -----------------------------
        # Validate Token
        # -----------------------------

        if message.get("token") != TOKEN:

            logger.warning(
                f"Invalid token from {addr}"
            )

            client.sendall(
                b"INVALID_TOKEN"
            )

            return

        # -----------------------------
        # Execute Command
        # -----------------------------

        command = message.get("command")

        data = message.get(
            "data",
            {}
        )

        success = execute(
            command,
            data
        )

        if success:

            client.sendall(b"OK")

        else:

            client.sendall(b"FAILED")

    except json.JSONDecodeError:

        logger.exception(
            "Invalid JSON Received"
        )

        try:

            client.sendall(
                b"INVALID_JSON"
            )

        except Exception:
            pass

    except Exception:

        logger.exception(
            "Command Execution Failed"
        )

        try:

            client.sendall(
                b"ERROR"
            )

        except Exception:
            pass

    finally:

        try:

            client.close()

        except Exception:
            pass


# -----------------------------------------
# Start Agent Listener
# -----------------------------------------

def start_listener():

    server = socket.socket(
        socket.AF_INET,
        socket.SOCK_STREAM
    )

    server.setsockopt(
        socket.SOL_SOCKET,
        socket.SO_REUSEADDR,
        1
    )

    server.bind(
        (
            HOST,
            PORT
        )
    )

    server.listen(10)

    logger.info("=" * 60)
    logger.info(
        f"Agent Listening on {HOST}:{PORT}"
    )
    logger.info("=" * 60)

    while True:

        try:

            logger.info(
                "Waiting for incoming command..."
            )

            client, addr = server.accept()

            threading.Thread(

                target=handle_client,

                args=(
                    client,
                    addr
                ),

                daemon=True,

                name=f"AgentClient-{addr[1]}"

            ).start()

        except Exception:

            logger.exception(
                "Listener Error"
            )