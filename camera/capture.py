import cv2
import time
import socket

from datetime import datetime

from face_recognition_module.recognizer import recognize_face
from camera.camera_service import open_camera
from camera.evidence_recorder import evidence_recorder
from camera.recorders.audio_recorder import audio_recorder

from services.event_service import create_event
from services.evidence_folder import create_evidence_folder
from services.audit_service import create_audit_log
from services.risk_engine import calculate_risk
from services.socket_service import send_live_alert
from services.dashboard_notifier import notify_dashboard
from services.evidence_service import (
    create_evidence,
    update_evidence
)
from services.security_session import security_session
from services.security_session_service import start_session
from services.evidence_metadata import save_metadata

from notifications.email_service import (
    send_email_async
)
import threading

capture_lock = threading.Lock()


def capture_photo():
    if not capture_lock.acquire(blocking=False):
        print("Capture already running")
        return

    try:

        print("STEP 1 - Before open_camera()")

        for i in range(3):

            print(f"Attempt {i + 1}")

            camera = open_camera()
            print("STEP 1 - Calling open_camera()")

            print("STEP 2 - Returned from open_camera()", camera)

            if camera is not None:
                break

            time.sleep(0.5)

        print("STEP 2 - After open_camera()")

        if camera is None:

            print(
                "Camera Not Available"
            )

            # A capture was triggered (failed login / unknown face on a
            # correct password / USB insertion) but the webcam couldn't
            # be opened at all - that's itself worth knowing about, since
            # it's exactly what you'd see if someone physically covered,
            # unplugged, or disabled the camera to avoid being caught.
            try:

                display_time = datetime.now().strftime(
                    "%A, %d %B %Y | %I:%M:%S %p"
                )

                send_email_async(
                    subject="⚠️ SecureWatch: Camera Unavailable",
                    body=f"""
⚠️ SECURITY EVENT TRIGGERED, BUT NO PHOTO COULD BE CAPTURED

📅 Time:
{display_time}

The camera could not be opened after 3 attempts. This can mean the
webcam is disconnected, disabled, in use by another application, or
that its lens/cover is physically blocked.

No photo evidence is available for this event. Check the device in
person if this is unexpected.

SecureWatch AI Security System
""",
                )

                create_audit_log(
                    action="CAMERA_UNAVAILABLE",
                    module="CAMERA",
                    details="Capture triggered but camera could not be opened after 3 attempts",
                    status="FAILURE"
                )

                send_live_alert(
                    title="⚠️ Camera Unavailable",
                    message="A security event fired but the camera could not be opened.",
                    level="warning"
                )

            except Exception as alert_error:

                print(
                    "Failed to send camera-unavailable alert:",
                    alert_error
                )

            return

        time.sleep(0.2)

        ret = False
        frame = None

        for _ in range(3):

            ret, frame = camera.read()

            if ret:
                break

            time.sleep(0.2)

        if not ret:

            print(
                "Photo Capture Failed"
            )

            return

        event = create_evidence_folder()
        event_id = event["event_id"]
        event_folder =event["folder"]
        display_time = datetime.now().strftime(
            "%A, %d %B %Y | %I:%M:%S %p"
        )
        photo_path = str(
            event_folder / "photo.jpg"
        )

        saved = cv2.imwrite(
            photo_path,
            frame
        )

        if not saved:

            print(
                "Photo Save Failed"
            )

            return

        print(
            "Photo Saved:",
            photo_path
        )

        # CREATE DASHBOARD URL BEFORE FACE CHECK

        try:

            local_ip = socket.gethostbyname(
                socket.gethostname()
            )

        except:

            local_ip = "127.0.0.1"

        dashboard_url = (
            f"https://{local_ip}:5000"
        )

                # ----------------------------------
        # Face Recognition
        # ----------------------------------

        result = recognize_face(
            photo_path
        )

        print(result)

        print("STEP A - Face recognition finished")

        if result["owner"]:
            print("STEP B - OWNER PATH")
        else:
            print("STEP C - INTRUDER PATH")

        # ----------------------------------
        # OWNER
        # ----------------------------------

        if result["owner"]:

            print(
                f"OWNER DETECTED ({result['confidence']}%)"
            )

            create_event(
                event_id=event_id,
                event_type="OWNER_LOGIN",
                risk_score=0,
                status="SAFE"
            )

            create_evidence(
                event_id=event_id,
                photo_path=photo_path,
                video_path=None,
                audio_path=None
            )

            save_metadata(
                folder=event_folder,
                risk={
                    "risk_score": 0,
                    "risk_level": "SAFE"
                },
                owner=True,
                event_type="OWNER_LOGIN",
                photo=photo_path,
                video=None,
                audio=None
            )

            create_audit_log(
                action="OWNER_LOGIN",
                module="FACE_RECOGNITION",
                details=f"Owner verified ({result['confidence']}%)",
                status="SUCCESS"
            )
            
            send_live_alert(
                title="✅ Owner Login",
                message="Authorized user verified.",
                level="success"
            )

            send_email_async(
                subject="✅ SecureWatch Login Notification",
                body=f"""
Laptop accessed successfully.

Time:
{display_time}

Face Recognition:
OWNER VERIFIED

Confidence:
{result['confidence']}%

Dashboard:
{dashboard_url}

Status:
SAFE LOGIN
""",
            attachment_path=photo_path
            )
            if camera is not None:

                camera.release()

                camera = None

            cv2.destroyAllWindows()

            return
        
        # ----------------------------------
        # INTRUDER
        # ----------------------------------

        print(
            f"INTRUDER DETECTED ({result['confidence']}%)"
        )

        security_session.start()

        send_live_alert(
            title="🚨 Intruder Detected",
            message="Unknown face detected. Capturing evidence...",
            level="danger"
        )

        risk = calculate_risk(
            failed_login=True,
            unknown_face=True,
            multiple_attempts=False
        )

        start_session(
            session_type="EMERGENCY",
            risk_score=risk["risk_score"],
            status=risk["risk_level"]
        )

        print(
            f"Risk Score: {risk['risk_score']}"
        )

        print(
            f"Risk Level: {risk['risk_level']}"
        )
        
        create_event(
            event_id=event_id,
            event_type="CAMERA_CAPTURE",
            risk_score=risk["risk_score"],
            status=risk["risk_level"]
        )
            
        create_evidence(
            event_id=event_id,
            photo_path=photo_path,
            video_path="PROCESSING",
            audio_path="PROCESSING"
        )
        
        send_email_async(
            subject="🚨 SecureWatch Intruder Alert",
            body=f"""
🚨 HIGH RISK INTRUDER DETECTED

📅 Time:
{display_time}

🎯 Risk Score:
{risk['risk_score']}

⚠️ Risk Level:
{risk['risk_level']}

🛡️ Dashboard:
{dashboard_url}

📍 Live Tracking:
{dashboard_url}/location

📂 Evidence Center:
{dashboard_url}/evidence

📜 Intrusion History:
{dashboard_url}/history

📸 Evidence:
Open dashboard to view photos and videos.

SecureWatch AI Security System
""",
            attachment_path=photo_path
        )
        print("STEP D - Email Started")

        send_live_alert(
            title="Email Started",
            message="Emergency email is being sent in background.",
            level="info"
        )
        
        

        def video_finished(video_path):

            print("Video Ready:", video_path)

            from pathlib import Path

            # Recording can fail entirely (see evidence_recorder.py) and
            # call back with video_path=None. Without this fallback,
            # Path(None).parent crashes immediately and none of the
            # code below ever runs - including update_evidence(), which
            # is what clears the "PROCESSING" placeholder. That crash
            # is exactly what was leaving events stuck on "PROCESSING"
            # indefinitely. event_folder (from the enclosing scope) is
            # already known regardless of whether the video succeeded.
            folder = Path(video_path).parent if video_path else event_folder
            audio_file = folder / "audio.wav"

            # Actually stop + save the recording started below, instead of
            # just assuming an audio.wav exists at this path. If audio
            # recording never started successfully (no mic, etc.) or
            # produced no data, fall back to no audio for this event
            # rather than pointing at a file that was never written -
            # that's what was causing "Audio not found" when opening an
            # event's Audio button.
            try:

                audio_recorder.stop()

                audio_path = str(audio_file) if audio_file.exists() else None

            except Exception as error:

                print(f"⚠️ Audio recording failed to save: {error}")
                audio_path = None

            save_metadata(
                folder=folder,
                risk=risk,
                owner=False,
                event_type="CAMERA_CAPTURE",
                photo=photo_path,
                video=video_path,
                audio=audio_path
            )

            update_evidence(
                event_id=event_id,
                video_path=video_path,
                audio_path=audio_path
            )

            # -----------------------------
            # Refresh Dashboard
            # -----------------------------

            send_live_alert(
                title="🎥 Video Saved",
                message="Evidence recording completed.",
                level="success"
            )
            notify_dashboard()

            security_session.stop()

            print("Security Session Ended")

        try:

            audio_recorder.start(str(event_folder / "audio.wav"))

        except Exception as error:

            print(f"⚠️ Could not start audio recording: {error}")

        evidence_recorder.record_async(
            event_folder=event_folder,
            callback=video_finished,
            post_seconds=10
        )
        print("STEP E - Video Recording Started")

        try: 

            create_audit_log(
                action="PHOTO_CAPTURED",
                module="CAMERA",
                details=f"Photo saved at {photo_path}",
                status="SUCCESS"
            )

            create_audit_log(
                action="RISK_ANALYZED",
                module="RISK_ENGINE",
                details=(
                    f"Risk Score={risk['risk_score']}, "
                    f"Risk Level={risk['risk_level']}"
                ),
                status="SUCCESS"
            )
            

            send_live_alert(
                title="Photo Saved",
                message="Photo saved. Video is processing in background.",
                level="success"
            )

        except Exception as e:

            print("Database Error:", e)

    finally:

        if camera is not None:
            camera.release()

        cv2.destroyAllWindows()

        print("FINALLY BLOCK REACHED")

        capture_lock.release()

        print("Capture Pipeline Finished")


if __name__ == "__main__":

    capture_photo()