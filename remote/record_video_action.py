from services.evidence_folder import (
    create_evidence_folder
)

from camera.evidence_recorder import (
    evidence_recorder
)

from services.event_service import (
    create_event
)

from services.evidence_service import (
    create_evidence
)

from services.audit_service import (
    create_audit_log
)


def record_video_only():

    event = create_evidence_folder()

    event_id = event["event_id"]

    folder = event["folder"]

    create_event(
        event_id=event_id,
        event_type="VIDEO_CAPTURE",
        risk_score=10,
        status="LOW"
    )

    def video_finished(video_path):

        create_evidence(
            event_id=event_id,
            photo_path=None,
            video_path=video_path,
            audio_path=None
        )

        create_audit_log(
            action="VIDEO_CAPTURE",
            module="CAMERA",
            details=f"Video saved at {video_path}",
            status="SUCCESS"
        )

        print(
            "🎥 Video Capture Saved"
        )

    evidence_recorder.record_async(
        event_folder=folder,
        callback=video_finished,
        post_seconds=15
    )

    return {
        "success": True,
        "message": "Recording 15 second video..."
    }