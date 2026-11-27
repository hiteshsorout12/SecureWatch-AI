from flask import Blueprint

from socket_manager import socketio

internal_bp = Blueprint(
    "internal",
    __name__
)


@internal_bp.route(
    "/internal/refresh",
    methods=["POST"]
)
def refresh_dashboard():

    socketio.emit(
        "analytics_update"
    )

    socketio.emit(
        "timeline_update"
    )

    socketio.emit(
        "risk_update"
    )

    return {
        "success": True
    }