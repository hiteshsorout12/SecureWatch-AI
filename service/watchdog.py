import time

from service.launcher import (
    check_processes
)

from services.logger import get_logger

logger = get_logger("watchdog")

class Watchdog:

    def __init__(self):

        self.running = False

    def start(self):

        if self.running:
            return

        self.running = True

        logger.info("Watchdog Started")

        while self.running:

            try:

                check_processes()

            except Exception as e:

                logger.exception(e)

            time.sleep(5)

    def stop(self):

        self.running = False

        logger.info("Watchdog Stopped")


watchdog = Watchdog()