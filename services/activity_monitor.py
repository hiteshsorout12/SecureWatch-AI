"""
Removed: this used to hook global keyboard/mouse events via pynput to
feed the (also-removed) behavioral-biometrics profiles.

Left in place as an inert no-op, rather than deleted outright, in case
anything still imports it - but nothing in the app should call start()
on this anymore (owner_monitor.py no longer does).

Why it was removed rather than fixed:
1. pynput was never actually installed (missing from requirements.txt
   and the venv) - every call to start() raised ModuleNotFoundError.
2. Even installed, it likely still wouldn't see real input: this app
   runs as a Windows Service in Session 0, and pynput's hooks
   (SetWindowsHookEx) are scoped to an interactive desktop session a
   Session-0 service process doesn't have. Making this genuinely work
   would need a separate per-user helper process started at logon, not
   a fix to this file.
3. As implemented, the behavioral "similarity" scoring was low-value
   even when working (simple average-interval/click-count comparison,
   not real keystroke-dynamics biometrics) - and a background process
   hooking every keypress interval is exactly the shape of code that
   gets flagged as a keylogger, so it's not worth keeping around
   non-functional.

See services/owner_monitor.py and verification/current_user_verifier.py
for where this used to be wired in.
"""


class ActivityMonitor:

    def start(self):
        pass

    def stop(self):
        pass


activity_monitor = ActivityMonitor()