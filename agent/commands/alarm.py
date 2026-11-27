import threading
import winsound

from agent.logger import get_logger

logger = get_logger()

_alarm_stop = threading.Event()
_alarm_thread = None


def alarm_loop():

    logger.info("Alarm Thread Started")

    while not _alarm_stop.is_set():

        winsound.Beep(2500, 1000)

    logger.info("Alarm Thread Exited")


def start_alarm(data=None):

    global _alarm_thread

    if _alarm_thread and _alarm_thread.is_alive():

        logger.info("Alarm already running")

        return True

    _alarm_stop.clear()

    _alarm_thread = threading.Thread(
        target=alarm_loop,
        daemon=True,
        name="AlarmThread"
    )

    _alarm_thread.start()

    logger.info("Alarm Started")

    return True


def stop_alarm(data=None):

    _alarm_stop.set()

    logger.info("Alarm Stopped")

    return True