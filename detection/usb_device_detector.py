"""
Watches for USB devices being plugged in (storage, keyboards, unknown
peripherals - anything enumerating under a USB PnP path) and treats it
as a security event: alert email + evidence photo, the same response
path used for an unknown face on login.

This deliberately does NOT create its own Event/EvidenceFolder/
SecuritySession row - capture_photo() (triggered below via
remote_capture) already owns that whole pipeline end-to-end, the same
way failed_login_detector.py just triggers a capture and lets
capture_photo() do the rest. Creating a second Event here as well
caused a primary-key collision: evidence_folder.create_evidence_folder()
generates IDs at *second* resolution ("EVT_YYYYMMDD_HHMMSS"), so a
detector-created event and the capture-triggered event landed on the
same ID when they happened in the same second - which they always do,
since one directly triggers the other. This detector only logs its own
audit entry and sends the USB-specific email; everything else is
capture_photo()'s job.

This intentionally does not try to tell "safe" USB devices (a mouse
you plug in yourself) apart from suspicious ones (a data-exfiltration
drive, a BadUSB device, a rubber-ducky-style keystroke injector) -
that judgement call belongs to whoever's monitoring the alerts, not to
this detector. It just reports every insertion.
"""

from datetime import datetime
import os
import sys
import time
import threading
import traceback

import pythoncom
import win32com.client

from remote.capture_action import remote_capture
from services.logger import get_logger
from services.audit_service import create_audit_log
from services.socket_service import send_live_alert
from notifications.email_service import send_email_async

logger = get_logger()

logger.info("=" * 60)
logger.info("SecureWatch USB Device Detector Started")
logger.info(f"Python: {sys.executable}")
logger.info(f"Working Directory: {os.getcwd()}")
logger.info("=" * 60)

# Ignore duplicate WMI events (a single physical insertion can raise
# more than one PnP entity creation event) within this window.
DEDUPE_SECONDS = 10

last_event_time = None


def handle_usb_insertion(device_name, device_id):

    global last_event_time

    now = datetime.now()

    if (
        last_event_time is not None
        and
        (now - last_event_time).total_seconds() < DEDUPE_SECONDS
    ):
        return

    last_event_time = now

    print("\n" + "=" * 60)
    print("USB DEVICE INSERTED")
    print(f"Device : {device_name}")
    print(f"ID     : {device_id}")
    print("=" * 60)

    logger.warning(f"USB Device Inserted: {device_name} ({device_id})")

    try:

        display_time = now.strftime(
            "%A, %d %B %Y | %I:%M:%S %p"
        )

        create_audit_log(
            action="USB_INSERTED",
            module="USB_DETECTOR",
            details=f"{device_name} ({device_id})",
            status="SUCCESS"
        )

        send_live_alert(
            title="🔌 USB Device Inserted",
            message=f"{device_name} was just connected.",
            level="danger"
        )

        try:

            local_ip = "127.0.0.1"

            import socket as _socket

            local_ip = _socket.gethostbyname(
                _socket.gethostname()
            )

        except Exception:
            pass

        dashboard_url = f"https://{local_ip}:5000"

        send_email_async(
            subject="🔌 SecureWatch USB Alert",
            body=f"""
🔌 USB DEVICE INSERTED

📅 Time:
{display_time}

🖥️ Device:
{device_name}

🆔 Device ID:
{device_id}

🛡️ Dashboard:
{dashboard_url}

📜 History:
{dashboard_url}/history

📸 Evidence:
Capturing a photo now to identify who is at the device. A follow-up
email with the photo, risk score, and owner/intruder verdict will
arrive shortly.

SecureWatch AI Security System
"""
        )

        # Capture who is physically at the device right now. This owns
        # its own Event row, risk scoring, evidence, security session,
        # and its own owner/intruder email - see the module docstring
        # for why this detector doesn't also create an Event itself.
        threading.Thread(
            target=remote_capture,
            daemon=True
        ).start()

    except Exception:

        logger.exception("Failed to process USB insertion event")
        traceback.print_exc()


def watch_usb_devices():

    # WMI notification queries need COM initialized on the thread
    # that's calling into them.
    pythoncom.CoInitialize()

    try:

        wmi = win32com.client.GetObject("winmgmts:")

        # __InstanceCreationEvent fires for any new WMI instance -
        # filtering ISA 'Win32_PnPEntity' + PNPDeviceID LIKE 'USB%'
        # scopes it to devices actually enumerating on the USB bus
        # (storage, HID, network adapters, etc), not every PnP device
        # on the machine.
        query = (
            "SELECT * FROM __InstanceCreationEvent WITHIN 2 "
            "WHERE TargetInstance ISA 'Win32_PnPEntity' "
            "AND TargetInstance.PNPDeviceID LIKE 'USB%'"
        )

        watcher = wmi.ExecNotificationQuery(query)

        print("USB Device Detector Watching...")

        heartbeat = 0

        while True:

            try:

                # Blocks up to 5s waiting for the next event, then
                # returns control so we can log a heartbeat and stay
                # responsive rather than blocking forever.
                event = watcher.NextEvent(5000)

            except pythoncom.com_error:
                # Timeout with no new device event - normal, keep polling.
                heartbeat += 1

                if heartbeat % 24 == 0:
                    print(
                        f"USB Detector Alive : "
                        f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
                    )

                continue

            target = event.Properties_("TargetInstance").Value

            device_name = getattr(target, "Name", "Unknown Device")
            device_id = getattr(target, "PNPDeviceID", "Unknown")

            handle_usb_insertion(device_name, device_id)

    except Exception:

        logger.exception("USB watcher crashed")
        traceback.print_exc()

    finally:

        pythoncom.CoUninitialize()


if __name__ == "__main__":

    # Outer loop: if the WMI watcher itself dies (COM error, WMI
    # service restart, etc), don't let the whole detector process
    # exit - the launcher's health check would restart it anyway, but
    # recovering in-process avoids the gap between crash and restart.
    while True:

        try:

            watch_usb_devices()

        except Exception:

            logger.exception("USB Device Detector crashed, restarting in 5s")
            traceback.print_exc()
            time.sleep(5)