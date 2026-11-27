from flask import Flask
import os

print(os.getcwd())
from flask_cors import CORS
from flask import send_from_directory
from flask import send_file
from flask import Response
from flask import request

from api.audit_routes import audit_bp
from api.alert_routes import alert_bp
from api.evidence_routes import evidence_bp
from api.event_routes import event_bp
from api.user_routes import user_bp
from api.remote_routes import remote_bp
from api.device_routes import device_bp
from api.location_routes import location_bp
from api.latest_evidence_routes import latest_evidence_bp
from api.image_routes import image_bp
from api.evidence_gallery_routes import gallery_bp
from api.analytics_routes import analytics_bp
from api.risk_analytics_routes import risk_analytics_bp
from api.dashboard_alert_routes import dashboard_alerts_bp
from api.timeline_routes import timeline_bp
from api.socket_test_routes import socket_test_bp
from api.emergency_routes import emergency_bp
from api.event_details_routes import event_details_bp
from api.settings_routes import settings_bp
from api.webrtc_routes import webrtc_bp
from api.internal_routes import internal_bp
from api.auth_routes import auth_bp
from api.live_audio_routes import live_audio_bp

from services.auth_service import guard_blueprint, require_auth

from database.connection import engine
from database.base import Base

from models.device_status import DeviceStatus
from models.evidence import Evidence
from models.alert import Alert
from models.health_status import HealthStatus
from models.event import Event
from models.user import User
from models.face_profile import FaceProfile
from models.risk_assessment import RiskAssessment
from models.audit_log import AuditLog
from models.location_history import LocationHistory
from models.location_history import (
    LocationHistory
)
from models.security_session import SecuritySession
from models.settings import Settings

from socket_manager import socketio


from camera.stream import generate_frames, start_camera, stop_camera

# Create tables
Base.metadata.create_all(bind=engine)

print("All Tables Created")
# Flask App
app = Flask(__name__)
@app.before_request
def debug_request():
    print(f"REQUEST -> {request.method} {request.path}", flush=True)

CORS(app)

socketio.init_app(
    app,
    cors_allowed_origins="*",
    logger=True,
    engineio_logger=True
)
print("Async Mode:", socketio.async_mode)
print("Server:", socketio.server)
print("WSGI:", app.wsgi_app)


@app.route("/")
def home():

    return send_from_directory(
        "dashboard/frontend",
        "index.html"
    )

@app.route("/evidence")
def evidence_page():

    return send_from_directory(
        "dashboard/frontend",
        "evidence.html"
    )


@app.route("/location")
def location_page():

    return send_from_directory(
        "dashboard/frontend",
        "location.html"
    )
    
@app.route("/history")
def history_page():

    return send_from_directory(
        "dashboard/frontend",
        "history.html"
    )


@app.route("/style.css")
def css():

    return send_from_directory(
        "dashboard/frontend",
        "style.css"
    )


@app.route("/app.js")
def app_js():

    return send_from_directory(
        "dashboard/frontend",
        "app.js"
    )


@app.route("/evidence.js")
def evidence_js():

    return send_from_directory(
        "dashboard/frontend",
        "evidence.js"
    )


@app.route("/location.js")
def location_js():

    return send_from_directory(
        "dashboard/frontend",
        "location.js"
    )
    
@app.route("/history.js")
def history_js():

    return send_from_directory(
        "dashboard/frontend",
        "history.js"
    )
    
@app.route("/history.css")
def history_css():

    return send_from_directory(
        "dashboard/frontend",
        "history.css"
    )
    
@app.route("/manifest.json")
def manifest():

    return send_from_directory(
        "dashboard/frontend",
        "manifest.json"
    )
    
@app.route("/favicon.ico")
def favicon():

    return send_from_directory(
        "dashboard/frontend",
        "favicon.ico"
    )
    
@app.route("/video_feed")
@require_auth
def video_feed():

    start_camera()

    return Response(

        generate_frames(),

        mimetype="multipart/x-mixed-replace; boundary=frame"

    )

@app.route(
    "/video_stop",
    methods=["POST"]
)
@require_auth
def video_stop():

    stop_camera()

    return {
        "message": "Camera Stopped"
    }
    
@app.route("/device")
def device_page():

    return send_from_directory(
        "dashboard/frontend",
        "device.html"
    )


@app.route("/remote")
def remote_page():

    return send_from_directory(
        "dashboard/frontend",
        "remote.html"
    )


@app.route("/alerts")
def alerts_page():

    return send_from_directory(
        "dashboard/frontend",
        "alerts.html"
    )
    
@app.route("/socket.io.min.js")
def socketio_client():

    return send_from_directory(
        "dashboard/frontend",
        "socket.io.min.js"
    )

@app.route("/utils.js")
def utils_js():

    return send_from_directory(
        "dashboard/frontend",
        "utils.js"
    )


@app.route("/notification.js")
def notification_js():

    return send_from_directory(
        "dashboard/frontend",
        "notification.js"
    )


@app.route("/camera.js")
def camera_js():

    return send_from_directory(
        "dashboard/frontend",
        "camera.js"
    )


@app.route("/analytics.js")
def analytics_js():

    return send_from_directory(
        "dashboard/frontend",
        "analytics.js"
    )


@app.route("/remote.js")
def remote_js():

    return send_from_directory(
        "dashboard/frontend",
        "remote.js"
    )


@app.route("/socket.js")
def socket_js():

    return send_from_directory(
        "dashboard/frontend",
        "socket.js"
    )


@app.route("/dashboard.js")
def dashboard_js():

    return send_from_directory(
        "dashboard/frontend",
        "dashboard.js"
    )


@app.route("/settings")
def settings_page():

    return send_from_directory(
        "dashboard/frontend",
        "settings.html"
    )


@app.route("/settings.js")
def settings_js():

    return send_from_directory(
        "dashboard/frontend",
        "settings.js"
    )


@app.route("/login")
def login_page():

    return send_from_directory(
        "dashboard/frontend",
        "login.html"
    )


@app.route("/login.js")
def login_js():

    return send_from_directory(
        "dashboard/frontend",
        "login.js"
    )


@app.route("/login.css")
def login_css():

    return send_from_directory(
        "dashboard/frontend",
        "login.css"
    )
    
@app.route("/audio.js")
def audio_js():

    return send_from_directory(

        "dashboard/frontend",

        "audio.js"

    )
    
    
@app.route("/whoami")
def whoami():

    import os

    print(
        f"WHOAMI PID={os.getpid()}",
        flush=True
    )

    return {
        "pid": os.getpid()
    }

@app.route("/service-worker.js")
def service_worker():




    # Explicit mimetype, rather than letting send_from_directory guess it
    # via Python's mimetypes module. On Windows that guess comes from the
    # system registry, which very often has a broken or missing mapping
    # for .js - meaning this could get served as text/plain (or similar)
    # instead of an actual JavaScript type. Service workers strictly
    # require a real JS Content-Type or the browser refuses to register
    # them at all, with exactly the generic "unknown error" this was
    # producing.
    return send_from_directory(
        "dashboard/frontend",
        "service-worker.js",
        mimetype="application/javascript"
    )
    
@app.route("/<path:filename>")
def frontend_files(filename):
    return send_from_directory(
        "dashboard/frontend",
        filename
    )
    


    
# ----------------------------------------------------
# Require a valid JWT for every one of these blueprints.
# Previously NOTHING in this application checked authentication at all -
# the login page existed but had no backend route behind it, no password
# hashing, and nothing anywhere verified a token. This means routes like
# /remote/lock, /remote/alarm, /remote/panic, the live camera feed, and
# all recorded evidence were reachable by literally anyone who could
# reach the server, logged in or not.
#
# This MUST run before app.register_blueprint() for each of these -
# Flask locks down a blueprint's before_request setup the moment it's
# registered, and raises AssertionError if you try to attach one after.
#
# user_bp is deliberately excluded here: POST /users has its own
# bootstrap-aware check inside api/user_routes.py itself (allows
# unauthenticated creation only when zero users exist yet, so there's a
# way to create the first account), and GET /users has its own
# @require_auth decorator directly on the route instead.
#
# internal_bp is deliberately excluded: it's only ever called by the
# server itself (services/dashboard_notifier.py, over loopback) and has
# no way to attach a token. socket_test_bp is left unguarded as a
# diagnostic endpoint. auth_bp itself obviously can't require a token to
# log in.
# ----------------------------------------------------

for _protected_bp in (
    alert_bp,
    evidence_bp,
    event_bp,
    audit_bp,
    device_bp,
    remote_bp,
    location_bp,
    latest_evidence_bp,
    image_bp,
    gallery_bp,
    analytics_bp,
    risk_analytics_bp,
    dashboard_alerts_bp,
    timeline_bp,
    emergency_bp,
    event_details_bp,
    settings_bp,
    webrtc_bp,
    live_audio_bp,
):
    guard_blueprint(_protected_bp)

# Register Blueprints
app.register_blueprint(alert_bp)
app.register_blueprint(evidence_bp)
app.register_blueprint(user_bp)
app.register_blueprint(event_bp)
app.register_blueprint(audit_bp)
app.register_blueprint(device_bp)
app.register_blueprint(remote_bp)
app.register_blueprint(location_bp)
app.register_blueprint(latest_evidence_bp)
app.register_blueprint(image_bp)
app.register_blueprint(gallery_bp)
app.register_blueprint(analytics_bp)
app.register_blueprint(risk_analytics_bp)
app.register_blueprint(dashboard_alerts_bp)
app.register_blueprint(timeline_bp)
app.register_blueprint(socket_test_bp)
app.register_blueprint(emergency_bp)
app.register_blueprint(event_details_bp)
app.register_blueprint(settings_bp)
app.register_blueprint(webrtc_bp)
app.register_blueprint(internal_bp)
app.register_blueprint(auth_bp)
app.register_blueprint(live_audio_bp)

if __name__ == "__main__":

    print("=" * 60)
    print("🚀 SecureWatch AI HTTPS Server Starting")
    print("=" * 60)

    cert_file = os.path.join("ssl", "cert.pem")
    key_file = os.path.join("ssl", "key.pem")

    socketio.run(
        app,
        host="0.0.0.0",
        port=5000,
        debug=False,
        use_reloader=False,
        allow_unsafe_werkzeug=True,
        ssl_context=(cert_file, key_file)
    )