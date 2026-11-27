from agent.commands.lock import lock_pc
from agent.commands.alarm import (
    start_alarm,
    stop_alarm
)

from agent.logger import get_logger

logger = get_logger()

COMMANDS = {

    "LOCK": lock_pc,

    "ALARM_ON": start_alarm,

    "ALARM_OFF": stop_alarm,

}


def execute(command, data=None):

    if data is None:
        data = {}

    handler = COMMANDS.get(command)

    if handler is None:

        logger.warning(f"Unknown command: {command}")

        return False

    logger.info(
        f"Executing {command}"
    )

    try:

        return handler(data)

    except Exception:

        logger.exception(
            f"{command} failed"
        )

        return False