# test_lock.py

import subprocess

print("Starting...")

subprocess.Popen(
    "rundll32.exe user32.dll,LockWorkStation",
    shell=True
)

print("Finished")