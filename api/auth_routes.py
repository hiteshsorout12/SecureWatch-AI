import os
import re
import uuid

from flask import Blueprint, request, jsonify
from sqlalchemy.orm import sessionmaker

from database.connection import engine
from models.user import User
from services.auth_service import verify_password, create_token, hash_password
from services.logger import get_logger

logger = get_logger()

auth_bp = Blueprint(
    "auth",
    __name__
)

Session = sessionmaker(bind=engine)

USERNAME_RE = re.compile(r"^[a-zA-Z0-9_.]{3,50}$")


@auth_bp.errorhandler(Exception)
def _auth_error_handler(error):
    # Without this, an unhandled exception anywhere in this blueprint
    # (e.g. a database error) falls through to Flask's default HTML
    # error page. The frontend always expects JSON here, so that HTML
    # response breaks response.json() with a confusing "Unexpected
    # token '<'" error instead of showing what actually went wrong.
    # Full detail still goes to the server log either way.
    logger.exception("Unhandled error in auth route")

    return jsonify({
        "success": False,
        "message": "Something went wrong on the server. Check the server logs for details."
    }), 500


@auth_bp.route("/login", methods=["POST"])
def login():

    data = request.get_json(silent=True)

    if not data or not data.get("username") or not data.get("password"):

        return jsonify({
            "success": False,
            "message": "Missing username or password"
        }), 400

    session = Session()

    try:

        user = session.query(User).filter_by(
            username=data["username"]
        ).first()

        # Deliberately identical error message + roughly-equal-cost path
        # whether the username doesn't exist or the password is wrong -
        # avoids leaking which one was incorrect (username enumeration).
        if user is None or not verify_password(data["password"], user.password_hash):

            return jsonify({
                "success": False,
                "message": "Invalid username or password"
            }), 401

        token = create_token(user.id, user.username, user.role)

        return jsonify({
            "success": True,
            "token": token,
            "role": user.role
        })

    finally:

        session.close()


# ==========================================
# Signup (email/password)
# ==========================================

@auth_bp.route("/auth/signup", methods=["POST"])
def signup():
    """Bootstrap-only account creation: this only ever succeeds for the
    very first account on a fresh install, then closes permanently.

    This app is built for one owner, not open public registration -
    that matters a lot once the server is reachable from outside the
    home network (e.g. via a tunnel or reverse proxy): leaving this open
    would let anyone who finds the URL create their own account and
    get a live view of the camera, location, and evidence archive.
    After the first account exists, only an already-logged-in owner
    can create more accounts, via POST /users."""

    session = Session()

    try:

        if session.query(User.id).first() is not None:

            return jsonify({
                "success": False,
                "message": "Signup is closed. Ask the account owner to create your login."
            }), 403

        data = request.get_json(silent=True)

        required = ("name", "email", "username", "password")

        if not data or not all(data.get(field) for field in required):

            return jsonify({
                "success": False,
                "message": f"Missing one of: {', '.join(required)}"
            }), 400

        if not USERNAME_RE.match(data["username"]):

            return jsonify({
                "success": False,
                "message": "Username must be 3-50 characters: letters, numbers, '.' or '_' only"
            }), 400

        if len(data["password"]) < 8:

            return jsonify({
                "success": False,
                "message": "Password must be at least 8 characters"
            }), 400

        user = User(
            name=data["name"],
            email=data["email"],
            username=data["username"],
            password_hash=hash_password(data["password"]),
            role="owner"
        )

        session.add(user)
        session.commit()

        token = create_token(user.id, user.username, user.role)

        return jsonify({
            "success": True,
            "token": token,
            "role": user.role
        })

    finally:

        session.close()


# ==========================================
# Sign up / log in with Google
# ==========================================

@auth_bp.route("/auth/google", methods=["POST"])
def google_auth():
    """Verifies a Google ID token from the frontend's Google Identity
    Services button, then finds or creates a matching local account.

    Requires GOOGLE_CLIENT_ID to be set in .env - get one from
    https://console.cloud.google.com/apis/credentials (OAuth client ID,
    type "Web application"), and put the same value in
    dashboard/frontend/login.js as GOOGLE_CLIENT_ID for the button to
    render at all."""

    client_id = os.getenv("GOOGLE_CLIENT_ID")

    if not client_id:

        return jsonify({
            "success": False,
            "message": (
                "Google sign-in isn't configured on this server yet. "
                "Set GOOGLE_CLIENT_ID in .env."
            )
        }), 501

    data = request.get_json(silent=True)
    credential = data.get("credential") if data else None

    if not credential:

        return jsonify({
            "success": False,
            "message": "Missing Google credential"
        }), 400

    try:

        # Imported lazily so the rest of the app still runs fine on a
        # server that hasn't installed google-auth / doesn't use this
        # feature.
        from google.oauth2 import id_token as google_id_token
        from google.auth.transport import requests as google_requests

        payload = google_id_token.verify_oauth2_token(
            credential,
            google_requests.Request(),
            client_id
        )

    except Exception:

        return jsonify({
            "success": False,
            "message": "Invalid Google credential"
        }), 401

    google_id = payload.get("sub")
    email = payload.get("email")
    name = payload.get("name") or email

    if not google_id or not email:

        return jsonify({
            "success": False,
            "message": "Google account did not return an email"
        }), 400

    session = Session()

    try:

        user = session.query(User).filter_by(google_id=google_id).first()

        if user is None:

            # Not linked yet - if an account with this email already
            # exists (e.g. created via the normal signup form), link
            # Google sign-in to it instead of creating a duplicate.
            user = session.query(User).filter_by(email=email).first()

            if user is None:

                is_first_user = session.query(User.id).first() is None

                if not is_first_user:

                    return jsonify({
                        "success": False,
                        "message": "Signup is closed. Ask the account owner to create your login."
                    }), 403

                base_username = re.sub(r"[^a-zA-Z0-9_.]", "", email.split("@")[0])[:40] or "user"
                username = base_username

                if session.query(User).filter_by(username=username).first():
                    username = f"{base_username}_{uuid.uuid4().hex[:6]}"

                user = User(
                    name=name,
                    email=email,
                    username=username,
                    password_hash=None,
                    role="owner",
                    google_id=google_id
                )

                session.add(user)

            else:

                user.google_id = google_id

            session.commit()

        token = create_token(user.id, user.username, user.role)

        return jsonify({
            "success": True,
            "token": token,
            "role": user.role
        })

    finally:

        session.close()