import os
import cv2
import time
import subprocess
import sys

from flask import Blueprint
from flask import request
from flask import jsonify

from database.connection import SessionLocal
from models.settings import Settings

from services.startup_service import (
    enable_startup,
    disable_startup
)

settings_bp = Blueprint(
    "settings",
    __name__
)


# -----------------------------
# Get/Create Settings Row
# -----------------------------
def get_settings_record():

    db = SessionLocal()

    settings = db.query(
        Settings
    ).first()

    if not settings:

        settings = Settings()

        db.add(settings)

        db.commit()

        db.refresh(settings)

    return db, settings


# -----------------------------
# Get Settings
# -----------------------------
@settings_bp.route(
    "/api/settings",
    methods=["GET"]
)
def get_settings():

    db, settings = get_settings_record()

    result = {

        "startup":
            settings.startup,

        "notifications":
            settings.notifications,

        "email_alerts":
            settings.email_alerts,

        "alarm_sound":
            settings.alarm_sound,

        "email":
            settings.email

    }

    db.close()

    return jsonify(result)


# -----------------------------
# Save Settings
# -----------------------------
@settings_bp.route(
    "/settings",
    methods=["POST"]
)
def save_settings():

    data = request.get_json()

    db, settings = get_settings_record()

    settings.startup = data.get(
        "startup",
        settings.startup
    )

    settings.notifications = data.get(
        "notifications",
        settings.notifications
    )

    settings.email_alerts = data.get(
        "email_alerts",
        settings.email_alerts
    )

    settings.alarm_sound = data.get(
        "alarm_sound",
        settings.alarm_sound
    )

    # -----------------------------
    # Windows Startup
    # -----------------------------

    try:

        if settings.startup:

            enable_startup()

        else:

            disable_startup()

    except Exception as e:

        print(
            f"Startup Error: {e}"
        )

    db.commit()

    db.close()

    return jsonify({

        "success": True,

        "message":
            "Settings Saved Successfully"

    })


# -----------------------------
# Change Email
# -----------------------------
@settings_bp.route(
    "/settings/email",
    methods=["POST"]
)
def change_email():

    data = request.get_json()

    db, settings = get_settings_record()

    settings.email = data.get(
        "email",
        settings.email
    )

    db.commit()

    db.close()

    return jsonify({

        "success": True,

        "message":
            "Email Updated Successfully"

    })


# -----------------------------
# Reset Settings
# -----------------------------
@settings_bp.route(
    "/settings/reset",
    methods=["POST"]
)
def reset_settings():

    db, settings = get_settings_record()

    settings.startup = True
    settings.notifications = True
    settings.email_alerts = True
    settings.alarm_sound = True

    db.commit()

    db.close()

    return jsonify({

        "success": True,

        "message":
            "Settings Reset Successfully"

    })
    
@settings_bp.route(
    "/owner/register",
    methods=["POST"]
)
def register_owner():

    try:

        subprocess.run(

            [

                sys.executable,

                "face_recognition_module/register_owner.py"

            ],

            check=True

        )

        return jsonify({

            "success": True,

            "message": "Owner Face Registered Successfully"

        })

    except Exception as e:

        return jsonify({

            "success": False,

            "message": str(e)

        }), 500
        
@settings_bp.route(
    "/owner/upload-train",
    methods=["POST"]
)
def upload_train_owner():

    folder = (
        "face_recognition_module/owner"
    )

    os.makedirs(
        folder,
        exist_ok=True
    )

    files = request.files.getlist(
        "photos"
    )

    for file in files:

        file.save(

            os.path.join(

                folder,

                file.filename

            )

        )

    subprocess.run(

        [

            sys.executable,

            "face_recognition_module/register_owner.py"

        ],

        check=True

    )

    return {

        "success": True,

        "message":
            f"{len(files)} photos uploaded and owner retrained"

    }
    
@settings_bp.route(
    "/owner/capture-train",
    methods=["POST"]
)
def capture_train_owner():

    folder = (
        "face_recognition_module/owner"
    )

    os.makedirs(
        folder,
        exist_ok=True
    )

    camera = cv2.VideoCapture(0)

    count = 0

    while count < 5:

        success, frame = camera.read()

        if not success:

            continue

        filename = os.path.join(

            folder,

            f"owner_{int(time.time())}_{count}.jpg"

        )

        cv2.imwrite(

            filename,

            frame

        )

        count += 1

        time.sleep(1)

    camera.release()

    subprocess.run(

        [

            sys.executable,

            "face_recognition_module/register_owner.py"

        ],

        check=True

    )

    return {

        "success": True,

        "message":
            "5 owner photos captured and owner retrained"

    }