"""
WatsonMart REST API — Shared utilities
JWT encoding/decoding, response builders, auth decorator, serialisers,
and structured logging helpers.

All response envelopes follow the contract:

  Success → { "success": true,  "message": "...", "data": {} }
  Error   → { "success": false, "message": "...", "errors": [] }
"""

import logging
import jwt

from datetime import datetime, timedelta, timezone
from functools import wraps
from flask import request, current_app, jsonify

# ─── Module-level logger ─────────────────────────────────────────────────────

logger = logging.getLogger("watsonmart.api")


# ─── Consistent Response Builders ────────────────────────────────────────────

def success_response(data=None, message="Success", status_code=200):
    """Return a JSON success envelope.

    Shape:
        { "success": true, "message": "...", "data": <data> }
    """
    payload = {"success": True, "message": message}
    if data is not None:
        payload["data"] = data
    response = jsonify(payload)
    response.status_code = status_code
    return response


def error_response(message="An error occurred", status_code=400, errors=None):
    """Return a JSON error envelope.

    Shape:
        { "success": false, "message": "...", "errors": [...] }
    """
    payload = {
        "success": False,
        "message": message,
        "errors":  errors if isinstance(errors, list) else [],
    }
    response = jsonify(payload)
    response.status_code = status_code
    # Attach WWW-Authenticate challenge on 401 responses (RFC 6750)
    if status_code == 401:
        response.headers["WWW-Authenticate"] = 'Bearer realm="WatsonMart API"'
    return response


# ─── JWT Helpers ─────────────────────────────────────────────────────────────

JWT_ALGORITHM    = "HS256"
JWT_EXPIRY_HOURS = 24


def _secret() -> str:
    return current_app.config.get("SECRET_KEY", "dev-secret-key")


def generate_jwt(user_id: int) -> str:
    """Create a signed JWT for the given user_id (valid for JWT_EXPIRY_HOURS)."""
    now = datetime.now(timezone.utc)
    payload = {
        "sub": user_id,
        "iat": now,
        "exp": now + timedelta(hours=JWT_EXPIRY_HOURS),
    }
    return jwt.encode(payload, _secret(), algorithm=JWT_ALGORITHM)


def decode_jwt(token: str) -> dict:
    """
    Decode and validate a JWT.
    Raises jwt.ExpiredSignatureError or jwt.InvalidTokenError on failure.
    """
    return jwt.decode(token, _secret(), algorithms=[JWT_ALGORITHM])


# ─── Auth Decorator ───────────────────────────────────────────────────────────

def jwt_required(f):
    """
    Decorator that extracts and validates the Bearer JWT from the
    Authorization header, then injects the authenticated User as the
    first positional argument to the wrapped view function.

    Returns HTTP 401 JSON on any auth failure — never raises an exception.
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")

        if not auth_header.startswith("Bearer "):
            logger.warning(
                "AUTH_FAIL missing_token ip=%s path=%s",
                request.remote_addr, request.path,
            )
            return error_response(
                "Missing or invalid Authorization header. "
                "Provide: Authorization: Bearer <token>",
                401,
            )

        token = auth_header[7:]   # strip "Bearer "
        try:
            payload = decode_jwt(token)
        except jwt.ExpiredSignatureError:
            logger.warning(
                "AUTH_FAIL expired_token ip=%s path=%s",
                request.remote_addr, request.path,
            )
            return error_response("Token has expired. Please log in again.", 401)
        except jwt.InvalidTokenError as exc:
            logger.warning(
                "AUTH_FAIL invalid_token ip=%s path=%s err=%s",
                request.remote_addr, request.path, str(exc),
            )
            return error_response("Invalid token.", 401)

        user = _db_get_user(payload.get("sub"))
        if user is None:
            logger.warning(
                "AUTH_FAIL user_not_found sub=%s ip=%s",
                payload.get("sub"), request.remote_addr,
            )
            return error_response("User not found.", 401)

        if not user.is_active:
            logger.warning(
                "AUTH_FAIL account_disabled user_id=%s ip=%s",
                user.id, request.remote_addr,
            )
            return error_response("Account is disabled. Please contact support.", 403)

        return f(user, *args, **kwargs)

    return decorated


def _db_get_user(user_id):
    """Fetch a User by primary key, returning None on any error."""
    if user_id is None:
        return None
    try:
        from models import db, User
        return db.session.get(User, int(user_id))
    except Exception:
        return None


# ─── Request Logging Middleware ───────────────────────────────────────────────

def log_request(response):
    """Log every API request — attach via after_request on the API blueprint."""
    logger.info(
        "API %s %s %s ip=%s",
        request.method,
        request.path,
        response.status_code,
        request.remote_addr,
    )
    return response


# ─── Serialisers ─────────────────────────────────────────────────────────────

def serialize_user(user) -> dict:
    return {
        "id":          user.id,
        "username":    user.username,
        "email":       user.email,
        "first_name":  user.first_name,
        "last_name":   user.last_name,
        "full_name":   user.full_name,
        "phone":       user.phone,
        "is_admin":    user.is_admin,
        "is_verified": user.is_verified,
        "created_at":  user.created_at.isoformat() if user.created_at else None,
        "last_login":  user.last_login.isoformat()  if user.last_login  else None,
    }


def serialize_product(product) -> dict:
    return {
        "id":               product.id,
        "name":             product.name,
        "slug":             product.slug,
        "description":      product.description,
        "short_desc":       product.short_desc,
        "price":            float(product.price),
        "compare_price":    float(product.compare_price) if product.compare_price else None,
        "discount_percent": product.discount_percent,
        "sku":              product.sku,
        "stock":            product.stock,
        "in_stock":         product.in_stock,
        "low_stock":        product.low_stock,
        "is_featured":      product.is_featured,
        "is_bestseller":    product.is_bestseller,
        "is_new_arrival":   product.is_new_arrival,
        "avg_rating":       product.avg_rating,
        "review_count":     product.review_count,
        "category": {
            "id":   product.category.id,
            "name": product.category.name,
            "slug": product.category.slug,
        } if product.category else None,
        "primary_image": product.primary_image,
        "tags": [{"id": t.id, "name": t.name} for t in product.tags],
    }


def serialize_cart_item(item) -> dict:
    return {
        "id":            item.id,
        "product_id":    item.product_id,
        "product_name":  item.product.name,
        "product_sku":   item.product.sku,
        "unit_price":    float(item.product.price),
        "quantity":      item.quantity,
        "line_total":    float(item.line_total),
        "primary_image": item.product.primary_image,
    }


def serialize_order(order) -> dict:
    return {
        "id":               order.id,
        "order_number":     order.order_number,
        "status":           order.status,
        "payment_method":   order.payment_method,
        "payment_status":   order.payment_status,
        "subtotal":         float(order.subtotal),
        "tax_amount":       float(order.tax_amount),
        "shipping_cost":    float(order.shipping_cost),
        "discount_amount":  float(order.discount_amount),
        "grand_total":      float(order.grand_total),
        "coupon_code":      order.coupon_code,
        "notes":            order.notes,
        "tracking_number":  order.tracking_number,
        "shipping_address": {
            "name":    order.ship_name,
            "address": order.ship_address,
            "city":    order.ship_city,
            "state":   order.ship_state,
            "zip":     order.ship_zip,
            "country": order.ship_country,
            "phone":   order.ship_phone,
        },
        "items":      [serialize_order_item(i) for i in order.items],
        "created_at": order.created_at.isoformat() if order.created_at else None,
        "updated_at": order.updated_at.isoformat() if order.updated_at else None,
    }


def serialize_order_item(item) -> dict:
    return {
        "id":           item.id,
        "product_id":   item.product_id,
        "product_name": item.product_name,
        "product_sku":  item.product_sku,
        "quantity":     item.quantity,
        "unit_price":   float(item.unit_price),
        "line_total":   float(item.line_total),
    }
