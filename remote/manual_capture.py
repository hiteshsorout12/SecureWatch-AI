import cv2
import time

from camera.camera_service import open_camera
from services.event_service import create_event
from services.audit_service import create_audit_log
from services.evidence_folder import create_evidence_folder
from services.evidence_service import create_evidence

from services.socket_service import (
    publish_evidence,
    publish_analytics,
    publish_timeline,
    send_live_alert
)

def manual_capture():

    camera = open_camera()

    if camera is None:

        return {
            "success": False,
            "message": "Camera Not Available"
        }

    time.sleep(0.2)

    ret, frame = camera.read()

    camera.release()

    if not ret:

        return {
            "success": False,
            "message": "Capture Failed"
        }

    event = create_evidence_folder()

    photo_path = str(
        event["folder"] / "photo.jpg"
    )

    cv2.imwrite(
        photo_path,
        frame
    )

    create_event(
        event_id=event["event_id"],
        event_type="MANUAL_CAPTURE",
        risk_score=10,
        status="LOW"
    )
    
    create_evidence(
        event_id=event["event_id"],
        photo_path=photo_path,
        video_path=None,
        audio_path=None
    )
    
    create_audit_log(
        action="MANUAL_CAPTURE",
        module="CAMERA",
        details=f"Photo saved at {photo_path}",
        status="SUCCESS"
    )
    
    publish_evidence({
        "event_id": event["event_id"],
        "photo_path": photo_path,
        "video_path": None,
        "audio_path": None
    })

    publish_analytics()

    publish_timeline()

    send_live_alert(
        title="📸 Manual Capture",
        message="A photo was captured from the dashboard.",
        level="success"
    )

    return {
        "success": True,
        "message": "Photo Captured"
    }