from agent.client import send_command

from database.connection import SessionLocal
from models.settings import Settings


def remote_alarm():

    db = SessionLocal()

    try:

        settings = db.query(
            Settings
        ).first()

        if settings and not settings.alarm_sound:

            return {

                "success": False,

                "message":
                    "Alarm Sound Disabled"

            }

    finally:

        db.close()

    success = send_command("ALARM_ON")

    if success:

        return {

            "success": True,

            "message":
                "Emergency Alarm Activated"

        }

    return {

        "success": False,

        "message":
            "SecureWatch Agent Not Running"

    }


def stop_alarm():

    success = send_command("ALARM_OFF")

    if success:

        return {

            "success": True,

            "message":
                "Alarm Stopped"

        }

    return {

        "success": False,

        "message":
            "SecureWatch Agent Not Running"

    }