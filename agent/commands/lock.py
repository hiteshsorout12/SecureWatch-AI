import ctypes

from agent.logger import get_logger

logger = get_logger()


def lock_pc(data=None):

    try:

        logger.info("Locking workstation")

        result = ctypes.windll.user32.LockWorkStation()

        if result == 0:

            logger.error("LockWorkStation failed")

            return False

        logger.info("Workstation locked")

        return True

    except Exception:

        logger.exception("Unable to lock workstation")

        return False