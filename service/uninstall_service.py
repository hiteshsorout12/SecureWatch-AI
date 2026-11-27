import subprocess
import sys

print("=" * 60)
print("Uninstalling SecureWatch AI Service")
print("=" * 60)

# Stop Service
subprocess.run([
    sys.executable,
    "service/securewatch_service.py",
    "stop"
])

# Remove Service
subprocess.run([
    sys.executable,
    "service/securewatch_service.py",
    "remove"
])

print("=" * 60)
print("SecureWatch AI Successfully Removed")
print("=" * 60)