from flask import Blueprint, jsonify, request
from sqlalchemy.orm import sessionmaker

from database.connection import engine
from models.alert import Alert

alert_bp = Blueprint(
    "alerts",
    __name__
)

Session = sessionmaker(bind=engine)


@alert_bp.route("/alerts", methods=["GET"])
def get_alerts():

    session = Session()

    try:

        alerts = session.query(Alert).all()

        result = []

        for alert in alerts:

            result.append({
                "id": alert.id,
                "event_id": alert.event_id,
                "channel": alert.channel,
                "sent_status": alert.sent_status
            })

        return jsonify(result)

    finally:

        session.close()


@alert_bp.route("/alerts", methods=["POST"])
def create_alert():

    data = request.get_json(silent=True)

    if not data or not data.get("event_id") or not data.get("channel"):

        return jsonify({
            "success": False,
            "message": "Missing event_id or channel"
        }), 400

    session = Session()

    try:

        alert = Alert(
            event_id=data["event_id"],
            channel=data["channel"],
            sent_status=False
        )

        session.add(alert)
        session.commit()

        return jsonify({
            "message": "Alert Created Successfully"
        })

    finally:

        session.close()