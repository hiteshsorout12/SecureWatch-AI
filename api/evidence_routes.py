from flask import Blueprint
from flask import jsonify
from flask import request

from models.audit_log import AuditLog
from models.alert import Alert
from models.risk_assessment import RiskAssessment
from models.security_session import SecuritySession

import shutil
import os

from sqlalchemy import delete

from models.event import Event

from flask import send_file
import tempfile

from sqlalchemy.orm import sessionmaker

from database.connection import engine
from models.evidence import Evidence
from services.evidence_folder import resolve_evidence_path

from services.socket_service import (
    publish_analytics,
    publish_timeline,
    publish_device_status,
    send_live_alert
)

evidence_bp = Blueprint(
    "evidence",
    __name__
)

Session = sessionmaker(bind=engine)


@evidence_bp.route("/evidence", methods=["GET"])
def get_evidence():

    session = Session()

    try:

        evidence_list = session.query(Evidence).all()

        result = []

        for evidence in evidence_list:

            result.append({
                "id": evidence.id,
                "event_id": evidence.event_id,
                "photo_path": evidence.photo_path,
                "video_path": evidence.video_path,
                "audio_path": evidence.audio_path
            })

        return jsonify(result)

    finally:

        session.close()


@evidence_bp.route("/evidence", methods=["POST"])
def create_evidence():

    data = request.get_json(silent=True)

    required = ("event_id", "photo_path", "video_path", "audio_path")

    if not data or not all(field in data for field in required):

        return jsonify({
            "success": False,
            "message": f"Missing one of: {', '.join(required)}"
        }), 400

    # These paths later get read directly by /evidence/download/<event_id>
    # (shutil.copy + send_file) and by /image, /video, /audio. Without this
    # check, this endpoint would let anyone store an arbitrary path (e.g.
    # "../../../.env") that a later download/view request would then
    # happily serve back - a path traversal reachable through stored data
    # rather than a URL parameter directly.
    for field in ("photo_path", "video_path", "audio_path"):

        value = data.get(field)

        if value and resolve_evidence_path(value) is None:

            return jsonify({
                "success": False,
                "message": f"Invalid {field}: must be inside the evidence directory"
            }), 400

    session = Session()

    try:

        evidence = Evidence(
            event_id=data["event_id"],
            photo_path=data["photo_path"],
            video_path=data["video_path"],
            audio_path=data["audio_path"]
        )

        session.add(evidence)
        session.commit()

        return jsonify({
            "message": "Evidence Created Successfully"
        })

    finally:

        session.close()
    
@evidence_bp.route(
    "/evidence/download/<event_id>",
    methods=["GET"]
)
def download_event(event_id):

    session = Session()

    try:

        evidence = session.query(Evidence).filter(
            Evidence.event_id == event_id
        ).first()

        if not evidence:

            return jsonify({
                "error": "Evidence not found"
            }), 404

        temp_dir = tempfile.mkdtemp()

        if evidence.photo_path and os.path.exists(evidence.photo_path):
            shutil.copy(
                evidence.photo_path,
                temp_dir
            )

        if evidence.video_path and os.path.exists(evidence.video_path):
            shutil.copy(
                evidence.video_path,
                temp_dir
            )

        if evidence.audio_path and os.path.exists(evidence.audio_path):
            shutil.copy(
                evidence.audio_path,
                temp_dir
            )

        zip_path = shutil.make_archive(
            temp_dir,
            "zip",
            temp_dir
        )

        return send_file(
            zip_path,
            as_attachment=True,
            download_name=f"{event_id}.zip"
        )

    finally:

        session.close()
        
@evidence_bp.route(
    "/evidence/clear",
    methods=["DELETE"]
)
def clear_evidence():

    session = Session()

    try:

        # -----------------------------
        # Clear Database
        # -----------------------------

        session.query(Evidence).delete()

        session.query(Event).delete()

        session.query(Alert).delete()

        session.query(AuditLog).delete()

        session.query(RiskAssessment).delete()

        session.query(SecuritySession).delete()

        session.commit()

        # -----------------------------
        # Delete Evidence Files
        # -----------------------------

        folder = "evidence/events"

        if os.path.exists(folder):

            shutil.rmtree(folder)

        os.makedirs(
            folder,
            exist_ok=True
        )

        # -----------------------------
        # Refresh Dashboard
        # -----------------------------

        publish_analytics()

        publish_timeline()

        publish_device_status({

            "status": "ONLINE"

        })

        send_live_alert(

            title="🗑 Evidence Cleared",

            message="All evidence, events, alerts and timeline have been removed.",

            level="warning"

        )


        # -----------------------------
        # Response
        # -----------------------------

        return jsonify({

            "success": True,

            "message": "All Evidence Cleared Successfully"

        })

    except Exception as e:

        session.rollback()

        return jsonify({

            "success": False,

            "message": str(e)

        }), 500

    finally:

        session.close()
        
@evidence_bp.route(
    "/evidence/delete/<event_id>",
    methods=["DELETE"]
)
def delete_event(event_id):

    session = Session()

    try:

        evidence = session.query(
            Evidence
        ).filter(
            Evidence.event_id == event_id
        ).first()

        if not evidence:

            return jsonify({
                "success": False,
                "message": "Event Not Found"
            }), 404

        # Delete files
        for path in [
            evidence.photo_path,
            evidence.video_path,
            evidence.audio_path
        ]:

            if path and os.path.exists(path):

                try:
                    os.remove(path)
                except:
                    pass

        # Delete folder
        try:

            folder = os.path.dirname(
                evidence.photo_path
            )

            if os.path.exists(folder):

                shutil.rmtree(
                    folder,
                    ignore_errors=True
                )

        except:
            pass

        # Delete DB records
        session.query(Evidence).filter(
            Evidence.event_id == event_id
        ).delete()

        session.query(Event).filter(
            Event.id == event_id
        ).delete()

        session.commit()

        publish_analytics()
        publish_timeline()

        send_live_alert(

            title="🗑 Evidence Deleted",

            message=f"{event_id} removed.",

            level="warning"
        )

        return jsonify({

            "success": True,

            "message": "Event Deleted Successfully"

        })

    except Exception as e:

        session.rollback()

        return jsonify({

            "success": False,

            "message": str(e)

        }), 500

    finally:

        session.close()