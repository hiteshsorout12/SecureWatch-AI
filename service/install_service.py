import subprocess
import sys
import time


SERVICE_NAME = "SecureWatchAI"


def run(cmd):

    print("> " + " ".join(cmd))

    result = subprocess.run(
        cmd,
        capture_output=True,
        text=True
    )

    if result.stdout.strip():
        print(result.stdout.strip())

    if result.stderr.strip():
        print(result.stderr.strip())

    return result.returncode


print("=" * 60)
print("Installing SecureWatch AI Service")
print("=" * 60)

# Install
run([
    sys.executable,
    "service/securewatch_service.py",
    "--startup",
    "auto",
    "install"
])

time.sleep(2)

# Configure automatic restart on failure
run([
    "sc",
    "failure",
    SERVICE_NAME,
    "reset=",
    "0",
    "actions=",
    "restart/5000/restart/5000/restart/5000"
])

# Start Service
run([
    sys.executable,
    "service/securewatch_service.py",
    "start"
])

time.sleep(5)

# Verify
run([
    "sc",
    "query",
    SERVICE_NAME
])

print("=" * 60)
print("SecureWatch AI Installation Complete")
print("=" * 60)