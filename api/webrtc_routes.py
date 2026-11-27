from webrtc.engine import engine
from webrtc.ice_config import get_ice_servers

from flask import Blueprint
from flask import jsonify
from flask import request

from webrtc.signaling import (
    create_offer,
    receive_answer,
    add_candidate,
    close_peer
)

webrtc_bp = Blueprint(
    "webrtc",
    __name__
)


# ----------------------------------------
# ICE Server Config
# ----------------------------------------

@webrtc_bp.route(
    "/webrtc/ice-config",
    methods=["GET"]
)
def ice_config():

    return jsonify({
        "iceServers": get_ice_servers()
    })


# ----------------------------------------
# Offer
# ----------------------------------------

@webrtc_bp.route(
    "/webrtc/offer",
    methods=["POST"]
)
def offer():

    print("=" * 60)
    print("📡 WEBRTC OFFER")
    print("=" * 60)

    try:

        result = engine.execute(

            create_offer()

        )

    except TimeoutError as e:

        return jsonify({

            "success": False,

            "message": str(e)

        }), 504

    return jsonify(result)


# ----------------------------------------
# Answer
# ----------------------------------------

@webrtc_bp.route(
    "/webrtc/answer",
    methods=["POST"]
)
def answer():

    data = request.get_json(silent=True)

    if not data:

        return jsonify({

            "success": False,

            "message": "No Answer Received"

        }), 400

    print("=" * 60)
    print("📥 WEBRTC ANSWER")
    print("=" * 60)

    try:

        result = engine.execute(

            receive_answer(data)

        )

    except TimeoutError as e:

        return jsonify({

            "success": False,

            "message": str(e)

        }), 504

    status = 200 if result.get("success") else 400

    return jsonify(result), status


# ----------------------------------------
# ICE Candidate
# ----------------------------------------

@webrtc_bp.route(
    "/webrtc/candidate",
    methods=["POST"]
)
def candidate():

    data = request.get_json(silent=True)

    if not data:

        return jsonify({

            "success": False,

            "message": "No Candidate"

        }), 400

    try:

        result = engine.execute(

            add_candidate(data)

        )

    except TimeoutError as e:

        return jsonify({

            "success": False,

            "message": str(e)

        }), 504

    status = 200 if result.get("success") else 400

    return jsonify(result), status


# ----------------------------------------
# Close
# ----------------------------------------

@webrtc_bp.route(
    "/webrtc/close",
    methods=["POST"]
)
def close():

    data = request.get_json(silent=True)

    if not data:

        return jsonify({

            "success": False,

            "message": "Missing Session"

        }), 400

    print("=" * 60)
    print("🔴 WEBRTC CLOSED")
    print("=" * 60)

    try:

        result = engine.execute(

            close_peer(data)

        )

    except TimeoutError as e:

        return jsonify({

            "success": False,

            "message": str(e)

        }), 504

    status = 200 if result.get("success") else 400

    return jsonify(result), status