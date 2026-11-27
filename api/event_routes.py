from flask import Blueprint
from flask import jsonify
from flask import request

from flask import send_file

from sqlalchemy.orm import sessionmaker

from database.connection import engine
from models.event import Event

event_bp = Blueprint(
    "events",
    __name__
)

Session = sessionmaker(bind=engine)


@event_bp.route("/events", methods=["GET"])
def get_events():

    session = Session()

    try:

        events = session.query(Event).all()

        result = []

        for event in events:

            result.append({
                "id": event.id,
                "event_type": event.event_type,
                "risk_score": event.risk_score,
                "status": event.status
            })

        return jsonify(result)

    finally:

        session.close()


@event_bp.route("/events", methods=["POST"])
def create_event():

    data = request.get_json(silent=True)

    required = ("event_type", "risk_score", "status")

    if not data or not all(field in data for field in required):

        return jsonify({
            "success": False,
            "message": f"Missing one of: {', '.join(required)}"
        }), 400

    session = Session()

    try:

        event = Event(
            event_type=data["event_type"],
            risk_score=data["risk_score"],
            status=data["status"]
        )

        session.add(event)
        session.commit()

        return jsonify({
            "message": "Event Created Successfully"
        })

    finally:

        session.close()