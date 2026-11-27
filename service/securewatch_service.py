import sys
import os
from pathlib import Path
import threading
import time

PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Windows Services are started by the Service Control Manager with their
# working directory defaulting to C:\Windows\System32, not wherever the
# project actually lives. Every relative path in this project (.env,
# ssl/ certs, logs/, evidence/) assumes CWD is the project root - so
# without this, things that work fine when run interactively (python
# server.py from the project folder) can hang, fail to find files, or
# fail silently once running as an actual service.
os.chdir(PROJECT_ROOT)

import win32event
import win32service
import win32serviceutil
import servicemanager

from service.launcher import (
    start_all,
    stop_all,
    check_processes,
)

from services.logger import get_logger

logger = get_logger("service")


class SecureWatchService(win32serviceutil.ServiceFramework):

    _svc_name_ = "SecureWatchAI"
    _svc_display_name_ = "SecureWatch AI Security Service"
    _svc_description_ = "SecureWatch AI Intruder Detection Service"

    def __init__(self, args):
        super().__init__(args)

        self.stop_event = win32event.CreateEvent(
            None,
            0,
            0,
            None
        )

        self.running = True
        self.worker = None

    # --------------------------------------------------

    def launcher_loop(self):

        logger.info("Launcher Thread Started")

        try:

            start_all()

            while self.running:

                check_processes()

                time.sleep(5)

        except Exception:

            logger.exception("Launcher Thread Crashed")

        finally:

            stop_all()

            logger.info("Launcher Thread Stopped")

    # --------------------------------------------------

    def SvcDoRun(self):

        logger.info("Windows Service Starting")

        self.worker = threading.Thread(
            target=self.launcher_loop,
            daemon=True
        )

        self.worker.start()

        self.ReportServiceStatus(
            win32service.SERVICE_RUNNING
        )

        logger.info("Windows Service Running")

        while self.running:

            rc = win32event.WaitForSingleObject(
                self.stop_event,
                1000
            )

            if rc == win32event.WAIT_OBJECT_0:
                break

        logger.info("Service Loop Ended")

    # --------------------------------------------------

    def SvcStop(self):

        logger.info("SvcStop Requested")

        self.ReportServiceStatus(
            win32service.SERVICE_STOP_PENDING
        )

        self.running = False

        win32event.SetEvent(
            self.stop_event
        )

        if self.worker:

            self.worker.join(timeout=10)

        logger.info("Windows Service Stopped")


if __name__ == "__main__":

    logger.info("Service Command Received")

    win32serviceutil.HandleCommandLine(
        SecureWatchService
    )