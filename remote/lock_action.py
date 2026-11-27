from agent.client import send_command


def remote_lock():

    success = send_command("LOCK")

    if success:

        return {
            "success": True,
            "message": "Lock command sent."
        }

    return {
        "success": False,
        "message": "Agent not running."
    }