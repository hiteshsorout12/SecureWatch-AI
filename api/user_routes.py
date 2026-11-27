from flask import Blueprint
from flask import jsonify
from flask import request

from models.user import User
from database.connection import engine
from services.auth_service import hash_password, require_auth, get_current_user

from sqlalchemy.orm import sessionmaker

user_bp = Blueprint(
    "users",
    __name__
)

Session = sessionmaker(bind=engine)


# GET ALL USERS
@user_bp.route("/users", methods=["GET"])
@require_auth
def get_users():

    session = Session()

    try:

        users = session.query(User).all()

        result = []

        for user in users:

            result.append({
                "id": user.id,
                "name": user.name,
                "email": user.email,
                "username": user.username,
                "role": user.role
            })

        return jsonify(result)

    finally:

        session.close()


# CREATE USER
@user_bp.route("/users", methods=["POST"])
def create_user_api():

    data = request.get_json(silent=True)

    required = ("name", "email", "username", "password", "role")

    if not data or not all(data.get(field) for field in required):

        return jsonify({
            "success": False,
            "message": f"Missing one of: {', '.join(required)}"
        }), 400

    session = Session()

    try:

        # This route needs to work with no auth for exactly one case:
        # creating the very first user account, before any credentials
        # exist to log in with at all. Once at least one user exists,
        # require a valid token like every other write - otherwise
        # anyone on the network could create accounts indefinitely.
        any_users_exist = session.query(User.id).first() is not None

        if any_users_exist and get_current_user() is None:

            return jsonify({
                "success": False,
                "message": "Authentication required"
            }), 401

        if session.query(User).filter_by(username=data["username"]).first():

            return jsonify({
                "success": False,
                "message": "Username already taken"
            }), 409

        user = User(
            name=data["name"],
            email=data["email"],
            username=data["username"],
            password_hash=hash_password(data["password"]),
            role=data["role"]
        )

        session.add(user)
        session.commit()

        return jsonify({
            "message": "User Created Successfully"
        })

    finally:

        session.close()