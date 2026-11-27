import socket
LOCK_PORT = 45891
_lock_socket = None
import sys
import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# See the matching comment in securewatch_service.py - guards against
# this running with an unexpected working directory (e.g. C:\Windows\
# System32, the SCM default) breaking every relative path in the app.
os.chdir(PROJECT_ROOT)

import subprocess
import time
import atexit

from services.logger import get_logger
from camera.camera_manager import camera_manager

BASE_DIR = Path(__file__).resolve().parent.parent

processes = {}


logger = get_logger("launcher")
# ----------------------------------------------------
# Start Process
# ----------------------------------------------------

def start_process(name, command):

    if name in processes:

        process = processes[name]

        if process.poll() is None:

            logger.info(f"{name} already running")

            return process

    logger.info(f"Starting {name}")

    process = subprocess.Popen(

        command,

        cwd=BASE_DIR

    )

    processes[name] = process

    return process


# ----------------------------------------------------
# Flask
# ----------------------------------------------------

def start_flask():

    return start_process(

        "Flask",

        [

            sys.executable,

            "server.py"

        ]

    )


# ----------------------------------------------------
# Failed Login Detector
# ----------------------------------------------------

def start_detector():

    return start_process(

        "Detector",

        [

            sys.executable,

            "-m",

            "detection.failed_login_detector"

        ]

    )


# ----------------------------------------------------
# Successful Login Detector
# ----------------------------------------------------

def start_success_detector():

    return start_process(

        "SuccessDetector",

        [

            sys.executable,

            "-m",

            "detection.successful_login_detector"

        ]

    )


# ----------------------------------------------------
# USB Device Detector
# ----------------------------------------------------

def start_usb_detector():

    return start_process(

        "UsbDetector",

        [

            sys.executable,

            "-m",

            "detection.usb_device_detector"

        ]

    )


# ----------------------------------------------------
# Live Location Tracker
# ----------------------------------------------------

def start_tracker():

    return start_process(

        "Tracker",

        [

            sys.executable,

            "-m",

            "tracking.device_tracker"

        ]

    )


# ----------------------------------------------------
# Agent (command listener)
# ----------------------------------------------------

def start_agent():

    return start_process(

        "Agent",

        [

            sys.executable,

            "-m",

            "agent.agent"

        ]

    )


def wait_for_flask(timeout=30):

    print("Waiting for Flask Server...")

    start = time.time()

    while time.time() - start < timeout:

        try:

            sock = socket.create_connection(

                ("127.0.0.1", 5000),

                timeout=1

            )

            sock.close()

            print("Flask Ready")

            return True

        except:

            time.sleep(1)

    logger.error("Flask Startup Timeout")

    return False


# ----------------------------------------------------
# Start Everything
# ----------------------------------------------------

def start_all():

    print("=" * 60)
    logger.info("Starting SecureWatch AI")
    print("=" * 60)

    start_flask()

    start_agent()

    if wait_for_flask():

        start_detector()

        start_success_detector()

        start_usb_detector()

        start_tracker()

    else:

        logger.error("Detector not started")

    print("=" * 60)
    logger.info("All Components Started")
    print("=" * 60)


# ----------------------------------------------------
# Stop Everything
# ----------------------------------------------------

def stop_all():

    logger.info("Stopping SecureWatch AI")
    camera_manager.stop()

    for name, process in processes.items():

        try:

            if process.poll() is None:

                print(f"Stopping {name}")

                process.terminate()

                process.wait(timeout=5)

        except Exception:

            try:

                process.kill()

            except Exception:

                pass

    processes.clear()

    logger.info("All Components Stopped")

atexit.register(stop_all)


# ----------------------------------------------------
# Restart Single Process
# ----------------------------------------------------

def restart_process(name):

    if name not in processes:

        print(f"{name} not found")

        return

    process = processes[name]

    if process.poll() is None:

        process.terminate()

        process.wait(timeout=5)

    del processes[name]

    if name == "Flask":

        start_flask()

    elif name == "Detector":

        start_detector()

    elif name == "SuccessDetector":

        start_success_detector()

    elif name == "UsbDetector":

        start_usb_detector()

    elif name == "Tracker":

        start_tracker()

    elif name == "Agent":

        start_agent()


# ----------------------------------------------------
# Health Check
# ----------------------------------------------------

def check_processes():

    for name, process in list(processes.items()):

        if process.poll() is not None:

            logger.warning(f"{name} stopped unexpectedly")

            restart_process(name)
            
def ensure_single_instance():

    global _lock_socket

    _lock_socket = socket.socket(
        socket.AF_INET,
        socket.SOCK_STREAM
    )

    try:

        _lock_socket.bind(
            ("127.0.0.1", LOCK_PORT)
        )

    except OSError:

        print("=" * 60)
        print("SecureWatch AI is already running.")
        print("=" * 60)

        raise SystemExit(0)


# ----------------------------------------------------
# Main Loop
# ----------------------------------------------------

if __name__ == "__main__":

    ensure_single_instance()

    try:

        start_all()

        while True:

            check_processes()
            time.sleep(5)

    except KeyboardInterrupt:

        logger.info("Launcher interrupted")

        stop_all()

    except Exception:

        logger.exception("Launcher crashed")

        stop_all()

        raise

    finally:

        if _lock_socket:

            _lock_socket.close()