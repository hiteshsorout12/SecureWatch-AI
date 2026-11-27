import os
import datetime

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError, InvalidHashError

from flask import request, jsonify
from functools import wraps

from dotenv import load_dotenv

load_dotenv()

# ==========================================
# Config
# ==========================================

# A real deployment should set this in .env - if it's ever missing, fail
# loudly at import time rather than silently signing tokens with a
# predictable/empty key, which would make them trivially forgeable.
JWT_SECRET = os.getenv("JWT_SECRET")

if not JWT_SECRET:
    raise RuntimeError(
        "JWT_SECRET is not set in the environment (.env). "
        "Generate one (e.g. python -c \"import secrets; print(secrets.token_hex(32))\") "
        "and set JWT_SECRET=<value> in .env before starting the server."
    )

JWT_ALGORITHM = "HS256"
JWT_EXPIRY_HOURS = 12

_hasher = PasswordHasher()


# ==========================================
# Password Hashing (Argon2)
# ==========================================

def hash_password(plain_password):

    return _hasher.hash(plain_password)


def verify_password(plain_password, password_hash):

    if not password_hash:
        return False

    try:

        _hasher.verify(password_hash, plain_password)

        return True

    except (VerifyMismatchError, InvalidHashError):

        return False


# ==========================================
# JWT Issuing / Verification
# ==========================================

def create_token(user_id, username, role):

    now = datetime.datetime.now(datetime.timezone.utc)

    payload = {
        "sub": user_id,
        "username": username,
        "role": role,
        "iat": now,
        "exp": now + datetime.timedelta(hours=JWT_EXPIRY_HOURS)
    }

    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


def decode_token(token):
    """Returns the decoded payload dict, or None if the token is missing,
    expired, or invalid in any way."""

    if not token:
        return None

    try:

        return jwt.decode(
            token,
            JWT_SECRET,
            algorithms=[JWT_ALGORITHM]
        )

    except jwt.PyJWTError:

        return None


def _extract_bearer_token():

    header = request.headers.get("Authorization", "")

    if header.startswith("Bearer "):
        return header[len("Bearer "):].strip()

    # Fallback for requests that can't attach custom headers at all:
    # <img src="...">, window.open() for video/audio playback, and the
    # MJPEG /video_feed stream. These are all plain browser-initiated GET
    # requests with no way to set an Authorization header, so the token
    # is passed as a query parameter instead for these specific cases.
    # (Slightly weaker than a header - URLs can end up in browser
    # history/server access logs/Referer headers - but it's the only
    # option for inline media, and the token still expires and can't be
    # used to do anything beyond reading whatever that one route serves.)
    query_token = request.args.get("token")

    if query_token:
        return query_token.strip()

    return None


def get_current_user():
    """Returns the decoded token payload for the current request, or None
    if there isn't a valid one. Safe to call from anywhere within a
    request - does not raise."""

    return decode_token(_extract_bearer_token())


# ==========================================
# Route Guard
# ==========================================

def require_auth(view_func):
    """Decorator for individual routes that need protecting."""

    @wraps(view_func)
    def wrapped(*args, **kwargs):

        user = get_current_user()

        if user is None:

            return jsonify({
                "success": False,
                "message": "Authentication required"
            }), 401

        request.current_user = user

        return view_func(*args, **kwargs)

    return wrapped


def require_role(role):
    """Like require_auth, but additionally requires the token's role
    claim to match. Use for especially destructive actions (shutdown,
    restart) where "any logged-in user" isn't a strict enough gate."""

    def decorator(view_func):

        @wraps(view_func)
        def wrapped(*args, **kwargs):

            user = get_current_user()

            if user is None:

                return jsonify({
                    "success": False,
                    "message": "Authentication required"
                }), 401

            if user.get("role") != role:

                return jsonify({
                    "success": False,
                    "message": "Insufficient permissions"
                }), 403

            request.current_user = user

            return view_func(*args, **kwargs)

        return wrapped

    return decorator


def guard_blueprint(blueprint):
    """Protects every route on a blueprint at once via before_request,
    instead of decorating each route individually. Use this on any
    blueprint that serves sensitive data or triggers real actions
    (camera, alarms, locking the PC, evidence, WebRTC, etc.)."""

    @blueprint.before_request
    def _check_auth():

        user = get_current_user()

        if user is None:

            return jsonify({
                "success": False,
                "message": "Authentication required"
            }), 401

        request.current_user = user