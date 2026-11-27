from datetime import datetime
import os
import time
import threading
import traceback
import sys
import win32evtlog

from remote.capture_action import remote_capture
from services.logger import get_logger

SERVER = "localhost"
LOG_TYPE = "Security"

last_detected = None
last_intrusion_time = None
heartbeat = 0

logger = get_logger()

logger.info("=" * 60)
logger.info("SecureWatch Failed Login Detector Started")
logger.info(f"Python: {sys.executable}")
logger.info(f"Working Directory: {os.getcwd()}")
logger.info("=" * 60)


def run_capture():

    try:

        print("Starting Security Capture...")

        remote_capture()

        print("Security Capture Started")

    except Exception:

        print("Capture Failed")

        traceback.print_exc()


while True:

    heartbeat += 1

    if heartbeat % 20 == 0:

        print(
            f"Detector Alive : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        )

    hand = None

    try:

        hand = win32evtlog.OpenEventLog(
            SERVER,
            LOG_TYPE
        )

        flags = (
            win32evtlog.EVENTLOG_BACKWARDS_READ
            |
            win32evtlog.EVENTLOG_SEQUENTIAL_READ
        )

        events = win32evtlog.ReadEventLog(
            hand,
            flags,
            0
        )

        found_new_event = False

        for event in events:

            event_id = event.EventID & 0xFFFF

            if event_id != 4625:
                continue

            current_event = event.RecordNumber

            if current_event == last_detected:
                continue

            last_detected = current_event

            event_time = datetime.now()

            # Ignore duplicate detections for 20 seconds
            if (
                last_intrusion_time is not None
                and
                (
                    event_time -
                    last_intrusion_time
                ).total_seconds() < 20
            ):
                continue

            last_intrusion_time = event_time

            print("\n" + "=" * 60)
            print("FAILED LOGIN DETECTED")
            print("=" * 60)

            print(f"Record Number : {event.RecordNumber}")
            print(f"Event Time    : {event.TimeGenerated}")

            threading.Thread(
                target=run_capture,
                daemon=True
            ).start()

            print("Capture Thread Started")
            print("=" * 60)

            found_new_event = True

            break

        if not found_new_event:

            pass

    except Exception:

        print("\n DETECTOR ERROR")

        traceback.print_exc()

        time.sleep(5)

    finally:

        try:

            if hand is not None:

                win32evtlog.CloseEventLog(hand)

        except Exception:

            pass

    time.sleep(3)