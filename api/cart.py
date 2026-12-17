"""
WatsonMart REST API — Cart endpoints
GET    /api/cart
POST   /api/cart/add
POST   /api/cart/update
DELETE /api/cart/remove/<product_id>
DELETE /api/cart/clear

All endpoints require JWT authentication.
All error responses return JSON; no HTML is ever produced.
"""

from flask import request, Blueprint
from models import db, Product, Cart, CartItem
from utils import get_or_create_cart, calculate_order_totals
from .utils import (
    success_response, error_response,
    jwt_required, serialize_cart_item,
    logger,
)

cart_api_bp = Blueprint("api_cart", __name__)


# ─── Private helper ───────────────────────────────────────────────────────────

def _cart_summary(cart) -> dict:
    """Build the full cart data dict."""
    items  = cart.items.all()
    totals = calculate_order_totals(cart)
    return {
        "cart_id":     cart.id,
        "item_count":  cart.item_count,
        "subtotal":    float(cart.subtotal),
        "tax":         totals["tax"],
        "shipping":    totals["shipping"],
        "grand_total": totals["grand"],
        "items":       [serialize_cart_item(i) for i in items],
    }


# ─── GET /api/cart ────────────────────────────────────────────────────────────

@cart_api_bp.route("/cart", methods=["GET"])
@jwt_required
def get_cart(current_user):
    """
    Return the authenticated user's current cart with all items and totals.

    Requires: Authorization: Bearer <token>

    Returns:
        200 + cart
        401 – missing or invalid token
    """
    cart = get_or_create_cart(current_user)
    logger.info("GET_CART user_id=%s items=%s", current_user.id, cart.item_count)
    return success_response(
        data=_cart_summary(cart),
        message="Cart retrieved successfully.",
    )


# ─── POST /api/cart/add ───────────────────────────────────────────────────────

@cart_api_bp.route("/cart/add", methods=["POST"])
@jwt_required
def add_to_cart(current_user):
    """
    Add a product to the cart, or increase its quantity if already present.

    Request body (JSON):
        product_id (int, required)  – product to add
        quantity   (int, default 1) – units to add (must be >= 1)

    Returns:
        201 + updated cart
        400 – validation error or out of stock
        401 – missing or invalid token
        404 – product not found
    """
    body = request.get_json(silent=True)
    if not body:
        return error_response(
            "Request body must be JSON. Set Content-Type: application/json.", 400
        )

    product_id = body.get("product_id")
    raw_qty    = body.get("quantity", 1)

    # Validate product_id
    if product_id is None:
        return error_response("product_id is required.", 400, errors=["product_id is required."])

    # Validate quantity — safe conversion
    try:
        quantity = int(raw_qty)
    except (TypeError, ValueError):
        return error_response("quantity must be an integer.", 400, errors=["quantity must be an integer."])

    if quantity < 1:
        return error_response("quantity must be at least 1.", 400, errors=["quantity must be >= 1."])

    product = Product.query.filter_by(id=product_id, is_active=True).first()
    if product is None:
        return error_response(f"Product with id {product_id} not found.", 404)

    if not product.in_stock:
        return error_response(f"'{product.name}' is currently out of stock.", 400)

    # Cap quantity at available stock
    quantity = min(quantity, product.stock)

    cart = get_or_create_cart(current_user)
    item = CartItem.query.filter_by(cart_id=cart.id, product_id=product.id).first()

    if item:
        item.quantity = min(item.quantity + quantity, product.stock)
    else:
        item = CartItem(cart_id=cart.id, product_id=product.id, quantity=quantity)
        db.session.add(item)

    db.session.commit()

    logger.info("ADD_TO_CART user_id=%s product_id=%s quantity=%s", current_user.id, product_id, quantity)

    return success_response(
        data=_cart_summary(cart),
        message=f"'{product.name}' added to cart.",
        status_code=201,
    )


# ─── POST /api/cart/update ────────────────────────────────────────────────────

@cart_api_bp.route("/cart/update", methods=["POST"])
@jwt_required
def update_cart(current_user):
    """
    Set the exact quantity for a product already in the cart.
    Send quantity=0 to remove the item.

    Request body (JSON):
        product_id (int, required) – product to update
        quantity   (int, required) – new quantity (0 removes the item)

    Returns:
        200 + updated cart
        400 – validation error
        401 – missing or invalid token
        404 – product not in cart
    """
    body = request.get_json(silent=True)
    if not body:
        return error_response(
            "Request body must be JSON. Set Content-Type: application/json.", 400
        )

    product_id = body.get("product_id")
    raw_qty    = body.get("quantity")

    validation_errors = []
    if product_id is None:
        validation_errors.append("product_id is required.")
    if raw_qty is None:
        validation_errors.append("quantity is required.")

    if validation_errors:
        return error_response("Validation failed.", 400, errors=validation_errors)

    try:
        quantity = int(raw_qty)
    except (TypeError, ValueError):
        return error_response("quantity must be an integer.", 400, errors=["quantity must be an integer."])

    if quantity < 0:
        return error_response("quantity cannot be negative.", 400, errors=["quantity must be >= 0."])

    cart = get_or_create_cart(current_user)
    item = CartItem.query.filter_by(cart_id=cart.id, product_id=product_id).first()
    if item is None:
        return error_response(f"Product id {product_id} is not in your cart.", 404)

    if quantity == 0:
        db.session.delete(item)
        db.session.commit()
        logger.info("UPDATE_CART_REMOVE user_id=%s product_id=%s", current_user.id, product_id)
        return success_response(
            data=_cart_summary(cart),
            message="Item removed from cart.",
        )

    # Cap at available stock
    item.quantity = min(quantity, item.product.stock)
    db.session.commit()

    logger.info("UPDATE_CART user_id=%s product_id=%s new_qty=%s", current_user.id, product_id, item.quantity)

    return success_response(
        data=_cart_summary(cart),
        message="Cart updated successfully.",
    )


# ─── DELETE /api/cart/remove/<product_id> ────────────────────────────────────

@cart_api_bp.route("/cart/remove/<int:product_id>", methods=["DELETE"])
@jwt_required
def remove_from_cart(current_user, product_id):
    """
    Remove a specific product entirely from the cart.

    Path params:
        product_id (int) – the product to remove

    Returns:
        200 + updated cart
        401 – missing or invalid token
        404 – product not in cart
    """
    cart = get_or_create_cart(current_user)
    item = CartItem.query.filter_by(cart_id=cart.id, product_id=product_id).first()
    if item is None:
        return error_response(f"Product id {product_id} is not in your cart.", 404)

    db.session.delete(item)
    db.session.commit()

    logger.info("REMOVE_FROM_CART user_id=%s product_id=%s", current_user.id, product_id)

    return success_response(
        data=_cart_summary(cart),
        message="Item removed from cart.",
    )


# ─── DELETE /api/cart/clear ───────────────────────────────────────────────────

@cart_api_bp.route("/cart/clear", methods=["DELETE"])
@jwt_required
def clear_cart(current_user):
    """
    Remove all items from the cart.

    Requires: Authorization: Bearer <token>

    Returns:
        200 + empty cart
        401 – missing or invalid token
    """
    cart = get_or_create_cart(current_user)
    CartItem.query.filter_by(cart_id=cart.id).delete()
    db.session.commit()

    logger.info("CLEAR_CART user_id=%s", current_user.id)

    return success_response(
        data=_cart_summary(cart),
        message="Cart cleared successfully.",
    )
