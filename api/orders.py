"""
WatsonMart REST API — Order endpoints
POST /api/orders         – place a new order from current cart
GET  /api/orders         – list the authenticated user's orders
GET  /api/orders/<id>    – retrieve a specific order

All endpoints require JWT authentication.
All error responses return JSON; no HTML is ever produced.
"""

from flask import request, Blueprint
from models import db, CartItem, Order, OrderItem
from utils import get_or_create_cart, calculate_order_totals
from .utils import (
    success_response, error_response,
    jwt_required, serialize_order,
    logger,
)

orders_api_bp = Blueprint("api_orders", __name__)

# Fields required in the shipping address portion of the order body
_REQUIRED_SHIP_FIELDS = [
    "ship_name", "ship_address", "ship_city",
    "ship_state", "ship_zip", "ship_phone",
]


# ─── POST /api/orders ─────────────────────────────────────────────────────────

@orders_api_bp.route("/orders", methods=["POST"])
@jwt_required
def create_order(current_user):
    """
    Place a new order from the authenticated user's current cart.

    Request body (JSON):
        ship_name      (str, required)
        ship_address   (str, required)
        ship_city      (str, required)
        ship_state     (str, required)
        ship_zip       (str, required)
        ship_phone     (str, required)
        ship_country   (str, default "United States")
        payment_method (str, default "cod") – cod | stripe | paypal | razorpay
        notes          (str, optional)

    Returns:
        201 + order
        400 – missing fields, empty cart, or stock errors
        401 – missing or invalid token
    """
    body = request.get_json(silent=True)
    if not body:
        return error_response(
            "Request body must be JSON. Set Content-Type: application/json.", 400
        )

    # Validate required shipping fields
    missing = [f for f in _REQUIRED_SHIP_FIELDS if not (body.get(f) or "").strip()]
    if missing:
        return error_response(
            "Missing required shipping fields.",
            400,
            errors=[f"'{f}' is required." for f in missing],
        )

    cart  = get_or_create_cart(current_user)
    items = cart.items.all()

    if not items:
        return error_response(
            "Your cart is empty. Add products before placing an order.", 400
        )

    # Validate stock for every item before committing
    stock_errors = []
    for ci in items:
        if ci.quantity > ci.product.stock:
            stock_errors.append(
                f"'{ci.product.name}' only has {ci.product.stock} unit(s) in stock "
                f"(you requested {ci.quantity})."
            )
    if stock_errors:
        return error_response(
            "One or more items exceed available stock.", 400, errors=stock_errors
        )

    totals = calculate_order_totals(cart)

    order = Order(
        order_number    = Order.generate_order_number(),
        user_id         = current_user.id,
        subtotal        = totals["subtotal"],
        tax_amount      = totals["tax"],
        shipping_cost   = totals["shipping"],
        discount_amount = totals["discount"],
        grand_total     = totals["grand"],
        payment_method  = (body.get("payment_method") or "cod").strip(),
        notes           = (body.get("notes") or "").strip() or None,
        ship_name       = body["ship_name"].strip(),
        ship_address    = body["ship_address"].strip(),
        ship_city       = body["ship_city"].strip(),
        ship_state      = body["ship_state"].strip(),
        ship_zip        = body["ship_zip"].strip(),
        ship_country    = (body.get("ship_country") or "United States").strip(),
        ship_phone      = body["ship_phone"].strip(),
    )
    db.session.add(order)
    db.session.flush()   # obtain order.id before adding items

    for ci in items:
        oi = OrderItem(
            order_id     = order.id,
            product_id   = ci.product.id,
            product_name = ci.product.name,
            product_sku  = ci.product.sku,
            quantity     = ci.quantity,
            unit_price   = ci.product.price,
            line_total   = ci.line_total,
        )
        db.session.add(oi)
        ci.product.stock      -= ci.quantity
        ci.product.sale_count  = (ci.product.sale_count or 0) + ci.quantity

    # Clear cart
    CartItem.query.filter_by(cart_id=cart.id).delete()
    db.session.commit()

    logger.info(
        "ORDER_CREATED user_id=%s order_number=%s grand_total=%.2f",
        current_user.id, order.order_number, float(order.grand_total),
    )

    return success_response(
        data=serialize_order(order),
        message=f"Order #{order.order_number} placed successfully.",
        status_code=201,
    )


# ─── GET /api/orders ──────────────────────────────────────────────────────────

@orders_api_bp.route("/orders", methods=["GET"])
@jwt_required
def list_orders(current_user):
    """
    Return all orders for the authenticated user, newest first.

    Query params:
        page     (int, default 1)
        per_page (int, default 10, max 50)
        status   (str) – filter by order status

    Returns:
        200 + orders + pagination
        400 – invalid status value
        401 – missing or invalid token
    """
    page     = max(1, request.args.get("page", 1, type=int))
    per_page = min(50, max(1, request.args.get("per_page", 10, type=int)))
    status   = request.args.get("status", "").strip().lower()

    query = Order.query.filter_by(user_id=current_user.id).order_by(Order.created_at.desc())

    if status:
        valid_statuses = Order.STATUS_CHOICES
        if status not in valid_statuses:
            return error_response(
                f"Invalid status '{status}'.",
                400,
                errors=[f"Valid values: {', '.join(valid_statuses)}."],
            )
        query = query.filter_by(status=status)

    pagination = query.paginate(page=page, per_page=per_page, error_out=False)

    logger.info("LIST_ORDERS user_id=%s total=%s", current_user.id, pagination.total)

    return success_response(
        data={
            "orders": [serialize_order(o) for o in pagination.items],
            "pagination": {
                "page":     pagination.page,
                "per_page": pagination.per_page,
                "total":    pagination.total,
                "pages":    pagination.pages,
                "has_next": pagination.has_next,
                "has_prev": pagination.has_prev,
            },
        },
        message="Orders retrieved successfully.",
    )


# ─── GET /api/orders/<order_id> ───────────────────────────────────────────────

@orders_api_bp.route("/orders/<int:order_id>", methods=["GET"])
@jwt_required
def get_order(current_user, order_id):
    """
    Return a specific order belonging to the authenticated user.

    Path params:
        order_id (int) – primary key of the order

    Returns:
        200 + order
        401 – missing or invalid token
        404 – order not found
    """
    order = Order.query.filter_by(id=order_id, user_id=current_user.id).first()
    if order is None:
        return error_response(f"Order with id {order_id} not found.", 404)

    logger.info("GET_ORDER user_id=%s order_id=%s", current_user.id, order_id)

    return success_response(
        data=serialize_order(order),
        message="Order retrieved successfully.",
    )
