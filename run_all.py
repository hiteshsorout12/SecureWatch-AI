"""
SecureWatch AI - unified launcher
==================================

Starts the Flask/SocketIO server (server.py) and the background agent
(agent/agent.py) together as one command, instead of needing two
separate terminals.

Usage:
    python run_all.py

Stops both cleanly on Ctrl+C.

Note: this is the "one command for local dev / manual runs" option.
For "start automatically on boot and keep running in the background"
on Windows, this project already has that covered separately via
services/startup_service.py and the service/ folder (Windows Service /
Scheduled Tasks) - use that instead of this script for a permanent
always-on install.

For reaching this server from outside your home network, see
NETWORK_ACCESS.md.
"""

import subprocess
import sys
import signal
import time
import os

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

PROCESSES = []
LOG_THREADS = []


def start(name, command):
    print(f"[run_all] starting {name}: {' '.join(command)}")

    child_env = os.environ.copy()
    child_env["PYTHONUTF8"] = "1"
    child_env["PYTHONIOENCODING"] = "utf-8"

    process = subprocess.Popen(
        command,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
        bufsize=1,
        env=child_env
    )

    PROCESSES.append((name, process))
    return process


def stream_output(name, process):
    try:
        for line in process.stdout:
            print(f"[{name}] {line}", end="")
    except Exception as error:
        # Never let a logging/decoding problem in this thread take the
        # rest of the session down - worst case, this specific
        # process's log output stops appearing, but the process itself
        # (and everything else) keeps running.
        print(f"[run_all] Lost log output for {name}: {error}")


def shutdown(*_args):
    print("\n[run_all] shutting down...")

    for name, process in PROCESSES:
        if process.poll() is None:
            print(f"[run_all] stopping {name}")
            process.terminate()

    deadline = time.time() + 8

    for name, process in PROCESSES:
        remaining = max(0, deadline - time.time())

        try:
            process.wait(timeout=remaining)
        except subprocess.TimeoutExpired:
            print(f"[run_all] force-killing {name}")
            process.kill()

    # Once every process is dead, its stdout pipe is closed, which lets
    # each stream_output() thread's `for line in process.stdout:` loop
    # end naturally. Give them a moment to actually do that before
    # exiting - without this, sys.exit() below can race with a daemon
    # thread mid-print(), which crashes with a low-level
    # "could not acquire lock for <stdout>" error at interpreter
    # shutdown. Harmless in practice (everything's already stopped by
    # that point) but ugly, and worth avoiding.
    for thread in LOG_THREADS:
        thread.join(timeout=2)

    sys.exit(0)


def main():
    try:
        from dotenv import load_dotenv
        load_dotenv()
    except ImportError:
        pass

    signal.signal(signal.SIGINT, shutdown)
    signal.signal(signal.SIGTERM, shutdown)

    server_process = start("server", [sys.executable, "server.py"])
    agent_process = start("agent", [sys.executable, "-m", "agent.agent"])
    tracker_process = start("tracker", [sys.executable, "-m", "tracking.device_tracker"])
    detector_process = start("detector", [sys.executable, "-m", "detection.failed_login_detector"])
    success_detector_process = start("success_detector", [sys.executable, "-m", "detection.successful_login_detector"])
    usb_detector_process = start("usb_detector", [sys.executable, "-m", "detection.usb_device_detector"])

    import threading

    for log_name, log_process in (
        ("server", server_process),
        ("agent", agent_process),
        ("tracker", tracker_process),
        ("detector", detector_process),
        ("success_detector", success_detector_process),
        ("usb_detector", usb_detector_process),
    ):
        thread = threading.Thread(
            target=stream_output,
            args=(log_name, log_process),
            daemon=True
        )
        thread.start()
        LOG_THREADS.append(thread)

    # If a process dies with a non-zero exit code, that's a real crash -
    # bring everything down rather than leaving a half-running system.
    # A clean exit (code 0) from the agent specifically is expected if
    # the Windows Service (see service/launcher.py) is already running
    # its own copy - agent/single_instance.py makes a second copy exit
    # cleanly rather than run twice, which isn't a failure worth killing
    # an otherwise-healthy server over.
    warned = set()

    while True:
        for name, process in PROCESSES:
            if process.poll() is not None:

                if process.returncode != 0:
                    print(f"[run_all] {name} exited unexpectedly (code {process.returncode})")
                    shutdown()

                elif name not in warned:
                    warned.add(name)
                    print(f"[run_all] {name} exited cleanly (code 0) - likely already running via the Windows Service. Continuing without it here.")

        time.sleep(1)


if __name__ == "__main__":
    main()