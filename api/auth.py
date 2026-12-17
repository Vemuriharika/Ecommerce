"""
WatsonMart REST API — Authentication endpoints
POST /api/login
POST /api/logout
GET  /api/profile

All error responses return JSON; no HTML is ever produced.
"""

import logging
from datetime import datetime, timezone

from flask import request, Blueprint

from models import db, User
from .utils import (
    success_response, error_response,
    generate_jwt, jwt_required,
    serialize_user,
    logger,
)

auth_api_bp = Blueprint("api_auth", __name__)


# ─── POST /api/login ─────────────────────────────────────────────────────────

@auth_api_bp.route("/login", methods=["POST"])
def login():
    """
    Authenticate a user and return a JWT.

    Request body (JSON):
        email    – registered email address
        password – plain-text password

    Returns:
        token (str) – Bearer JWT valid for 24 h
        user  (obj) – public user fields

    Errors:
        400 – missing / malformed body
        401 – invalid credentials
        403 – account disabled
    """
    body = request.get_json(silent=True)
    if not body:
        logger.warning("LOGIN_FAIL no_json_body ip=%s", request.remote_addr)
        return error_response(
            "Request body must be JSON. Set Content-Type: application/json.",
            400,
        )

    email    = (body.get("email")    or "").strip().lower()
    password = (body.get("password") or "").strip()

    validation_errors = []
    if not email:
        validation_errors.append("email is required.")
    if not password:
        validation_errors.append("password is required.")

    if validation_errors:
        logger.warning("LOGIN_FAIL validation ip=%s errors=%s", request.remote_addr, validation_errors)
        return error_response("Validation failed.", 400, errors=validation_errors)

    user = User.query.filter_by(email=email).first()

    if user is None or not user.check_password(password):
        logger.warning("LOGIN_FAIL invalid_credentials email=%s ip=%s", email, request.remote_addr)
        return error_response("Invalid email or password.", 401)

    if not user.is_active:
        logger.warning("LOGIN_FAIL account_disabled user_id=%s ip=%s", user.id, request.remote_addr)
        return error_response("Account is disabled. Please contact support.", 403)

    # Record last login
    user.last_login = datetime.now(timezone.utc).replace(tzinfo=None)
    db.session.commit()

    token = generate_jwt(user.id)

    logger.info("LOGIN_OK user_id=%s ip=%s", user.id, request.remote_addr)

    return success_response(
        data={"token": token, "user": serialize_user(user)},
        message="Login successful.",
        status_code=200,
    )


# ─── POST /api/logout ────────────────────────────────────────────────────────

@auth_api_bp.route("/logout", methods=["POST"])
@jwt_required
def logout(current_user):
    """
    Stateless JWT logout — instructs the client to discard the token.

    Requires: Authorization: Bearer <token>

    Note: No server-side token blacklist is maintained; clients must delete
          the token locally.

    Errors:
        401 – missing or invalid token
    """
    logger.info("LOGOUT_OK user_id=%s ip=%s", current_user.id, request.remote_addr)
    return success_response(message="Logged out successfully. Please discard your token.")


# ─── GET /api/profile ────────────────────────────────────────────────────────

@auth_api_bp.route("/profile", methods=["GET"])
@jwt_required
def profile(current_user):
    """
    Return the authenticated user's profile.

    Requires: Authorization: Bearer <token>

    Errors:
        401 – missing or invalid token
    """
    logger.info("PROFILE_OK user_id=%s ip=%s", current_user.id, request.remote_addr)
    return success_response(
        data=serialize_user(current_user),
        message="Profile retrieved successfully.",
    )
