import subprocess


def _run_power_command(args, success_message, failure_label):
    """Runs a Windows power-state command (shutdown/restart/sleep).

    Uses subprocess.run() with an argument list rather than a shell
    string, so there's no shell-injection surface at all - there's no
    user-controllable input going into these calls in the first place,
    but this is the safer pattern regardless.
    """

    try:

        subprocess.run(
            args,
            check=True,
            capture_output=True
        )

        return {
            "success": True,
            "message": success_message
        }

    except Exception as e:

        return {
            "success": False,
            "message": f"{failure_label} failed: {e}"
        }


def remote_shutdown():

    return _run_power_command(
        ["shutdown", "/s", "/t", "0"],
        "Shutdown command sent.",
        "Shutdown"
    )


def remote_restart():

    return _run_power_command(
        ["shutdown", "/r", "/t", "0"],
        "Restart command sent.",
        "Restart"
    )


def remote_sleep():

    return _run_power_command(
        ["rundll32.exe", "powrprof.dll,SetSuspendState", "0,1,0"],
        "Sleep command sent.",
        "Sleep"
    )