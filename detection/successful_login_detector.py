from datetime import datetime
import os
import time
import threading
import traceback
import sys
import win32evtlog

from camera.capture import capture_photo
from services.owner_monitor import owner_monitor
from services.logger import get_logger
from verification.login_verifier import verify_login

from remote.capture_action import (
    remote_capture
)

SERVER = "localhost"
LOG_TYPE = "Security"

# Windows Security event 4624 (successful logon) fires for many logon
# types - service accounts, network/share access, batch jobs, etc, not
# just someone sitting down at the keyboard. Only react to the logon
# types that mean "a person is now using this device":
#   2  = Interactive        (physical console login)
#   7  = Unlock              (waking from lock screen)
#   11 = CachedInteractive   (interactive login using cached creds, no DC)
INTERACTIVE_LOGON_TYPES = {"2", "7", "11"}

last_detected = None
last_login_time = None
heartbeat = 0

logger = get_logger()

logger.info("=" * 60)
logger.info("SecureWatch Successful Login Detector Started")
logger.info(f"Python: {sys.executable}")
logger.info(f"Working Directory: {os.getcwd()}")
logger.info("=" * 60)


def run_capture():

    try:

        print(
            "Verifying Logged In User..."
        )

        # Give the desktop/session a moment to settle and the webcam
        # a moment to be free of the lock-screen's own camera usage
        # (Windows Hello, etc.) before we try to open it ourselves.
        time.sleep(5)

        result = verify_login()

        if result is None:

            print(
                "Verification Failed"
            )

            return

        if result.status == "OWNER":

            print(
                "OWNER VERIFIED"
            )

            owner_monitor.stop()

            owner_monitor.start()

        else:
            print(
                "UNKNOWN PERSON"
            )

            # Reuse the full capture pipeline (photo + face check +
            # risk scoring + evidence + email alert + video/audio),
            # the same path a failed login goes through, instead of
            # just a bare photo - a correct password from an unknown
            # face is exactly the "shoulder surfed / shared password"
            # case this needs to catch.
            threading.Thread(
                target=capture_photo,
                daemon=True
            ).start()

        print(
            "Verification Complete"
        )

    except Exception as e:

        print(
            "Verification Error:",
            e
        )

        traceback.print_exc()


while True:

    heartbeat += 1

    if heartbeat % 20 == 0:

        print(
            f"Success Detector Alive : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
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

            if event_id != 4624:
                continue

            current_event = event.RecordNumber

            if current_event == last_detected:
                continue

            last_detected = current_event

            # StringInserts index 8 is Logon Type for a 4624 event.
            # Be defensive - if the field layout doesn't match what
            # we expect, don't crash the detector, just skip filtering
            # and let it through rather than silently going blind.
            logon_type = None

            try:

                inserts = event.StringInserts

                if inserts and len(inserts) > 8:
                    logon_type = inserts[8]

            except Exception:
                logon_type = None

            if (
                logon_type is not None
                and
                logon_type not in INTERACTIVE_LOGON_TYPES
            ):
                continue

            event_time = datetime.now()

            # Ignore duplicate detections for 20 seconds
            if (
                last_login_time is not None
                and
                (
                    event_time -
                    last_login_time
                ).total_seconds() < 20
            ):
                continue

            last_login_time = event_time

            print("\n" + "=" * 60)
            print("SUCCESSFUL LOGIN DETECTED")
            print("=" * 60)

            print(f"Record Number : {event.RecordNumber}")
            print(f"Event Time    : {event.TimeGenerated}")
            print(f"Logon Type    : {logon_type}")

            threading.Thread(
                target=run_capture,
                daemon=True
            ).start()

            print("Verification Thread Started")
            print("=" * 60)

            found_new_event = True

            break

        if not found_new_event:

            pass

    except Exception:

        print("\n SUCCESS DETECTOR ERROR")

        traceback.print_exc()

        time.sleep(5)

    finally:

        try:

            if hand is not None:

                win32evtlog.CloseEventLog(hand)

        except Exception:

            pass

    time.sleep(3)