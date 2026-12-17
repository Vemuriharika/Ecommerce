"""
WatsonMart E-Commerce Store - Cart & Checkout Blueprint
Add to cart, update, remove, apply coupon, checkout, order placement.
"""

from flask import (Blueprint, render_template, redirect, url_for, flash,
                   request, jsonify, current_app, session)
from flask_login import login_required, current_user

from models import db, Product, Cart, CartItem, Order, OrderItem, Coupon, Address
from forms import CheckoutForm, CouponForm
from utils import get_or_create_cart, calculate_order_totals

cart_bp = Blueprint("cart", __name__, url_prefix="/cart")

USD_TO_INR = 83.5  # Conversion rate: 1 USD = 83.5 INR


def _inr(amount):
    """Format a USD amount as Indian Rupees (₹)."""
    return f"₹{amount * USD_TO_INR:.2f}"


# ─── View Cart ────────────────────────────────────────────────────────────────

@cart_bp.route("/")
@login_required
def view_cart():
    cart     = get_or_create_cart(current_user)
    items    = cart.items.all()
    coupon   = _get_session_coupon()
    totals   = calculate_order_totals(cart, coupon)
    coupon_form = CouponForm()
    return render_template("cart.html",
        title="Shopping Cart",
        cart=cart,
        items=items,
        totals=totals,
        coupon=coupon,
        coupon_form=coupon_form,
    )


# ─── Add to Cart ─────────────────────────────────────────────────────────────

@cart_bp.route("/add/<int:product_id>", methods=["POST"])
@login_required
def add_to_cart(product_id):
    product = Product.query.get_or_404(product_id)
    quantity = int(request.form.get("quantity", 1))

    if not product.in_stock:
        if request.is_json:
            return jsonify({"success": False, "message": "Product is out of stock."})
        flash("Sorry, this product is out of stock.", "danger")
        return redirect(request.referrer or url_for("main.products"))

    if quantity < 1 or quantity > product.stock:
        quantity = min(max(quantity, 1), product.stock)

    cart = get_or_create_cart(current_user)
    item = CartItem.query.filter_by(cart_id=cart.id, product_id=product.id).first()

    if item:
        new_qty = min(item.quantity + quantity, product.stock)
        item.quantity = new_qty
    else:
        item = CartItem(cart_id=cart.id, product_id=product.id, quantity=quantity)
        db.session.add(item)

    db.session.commit()

    if request.is_json:
        return jsonify({
            "success": True,
            "message": f"'{product.name}' added to cart!",
            "cart_count": cart.item_count,
        })
    flash(f"'{product.name}' added to your cart!", "success")
    return redirect(request.referrer or url_for("cart.view_cart"))


# ─── Update Quantity ─────────────────────────────────────────────────────────

@cart_bp.route("/update/<int:item_id>", methods=["POST"])
@login_required
def update_cart(item_id):
    cart = get_or_create_cart(current_user)
    item = CartItem.query.filter_by(id=item_id, cart_id=cart.id).first_or_404()
    quantity = int(request.form.get("quantity", 1))

    if quantity < 1:
        db.session.delete(item)
    else:
        item.quantity = min(quantity, item.product.stock)
    db.session.commit()

    coupon  = _get_session_coupon()
    totals  = calculate_order_totals(cart, coupon)
    return jsonify({
        "success":    True,
        "subtotal":   _inr(totals['subtotal']),
        "tax":        _inr(totals['tax']),
        "shipping":   _inr(totals['shipping']),
        "discount":   _inr(totals['discount']),
        "grand":      _inr(totals['grand']),
        "cart_count": cart.item_count,
        "line_total": _inr(item.line_total) if quantity >= 1 else "0",
    })


# ─── Remove from Cart ─────────────────────────────────────────────────────────

@cart_bp.route("/remove/<int:item_id>", methods=["POST"])
@login_required
def remove_from_cart(item_id):
    cart = get_or_create_cart(current_user)
    item = CartItem.query.filter_by(id=item_id, cart_id=cart.id).first_or_404()
    db.session.delete(item)
    db.session.commit()

    coupon = _get_session_coupon()
    totals = calculate_order_totals(cart, coupon)
    return jsonify({
        "success":  True,
        "message":  "Item removed from cart.",
        "subtotal": _inr(totals['subtotal']),
        "grand":    _inr(totals['grand']),
        "cart_count": cart.item_count,
    })


# ─── Apply Coupon ─────────────────────────────────────────────────────────────

@cart_bp.route("/coupon/apply", methods=["POST"])
@login_required
def apply_coupon():
    form = CouponForm()
    if form.validate_on_submit():
        code = form.code.data.strip().upper()
        coupon = Coupon.query.filter_by(code=code).first()
        if not coupon:
            flash("Invalid coupon code.", "danger")
        else:
            cart   = get_or_create_cart(current_user)
            valid, msg = coupon.is_valid(float(cart.subtotal))
            if valid:
                session["coupon_id"] = coupon.id
                flash(f"Coupon '{code}' applied! You save {_inr(coupon.calculate_discount(float(cart.subtotal)))}", "success")
            else:
                flash(msg, "danger")
    return redirect(url_for("cart.view_cart"))


@cart_bp.route("/coupon/remove", methods=["POST"])
@login_required
def remove_coupon():
    session.pop("coupon_id", None)
    flash("Coupon removed.", "info")
    return redirect(url_for("cart.view_cart"))


# ─── Checkout ────────────────────────────────────────────────────────────────

@cart_bp.route("/checkout", methods=["GET", "POST"])
@login_required
def checkout():
    cart  = get_or_create_cart(current_user)
    items = cart.items.all()
    if not items:
        flash("Your cart is empty.", "warning")
        return redirect(url_for("cart.view_cart"))

    coupon = _get_session_coupon()
    totals = calculate_order_totals(cart, coupon)
    form   = CheckoutForm()
    addresses = Address.query.filter_by(user_id=current_user.id).all()

    # Pre-fill default address
    if request.method == "GET" and addresses:
        default = next((a for a in addresses if a.is_default), addresses[0])
        form.ship_name.data    = default.full_name
        form.ship_phone.data   = default.phone
        form.ship_address.data = default.address_line1
        form.ship_city.data    = default.city
        form.ship_state.data   = default.state
        form.ship_zip.data     = default.zip_code
        form.ship_country.data = default.country

    if form.validate_on_submit():
        order = Order(
            order_number   = Order.generate_order_number(),
            user_id        = current_user.id,
            subtotal       = totals["subtotal"],
            tax_amount     = totals["tax"],
            shipping_cost  = totals["shipping"],
            discount_amount= totals["discount"],
            grand_total    = totals["grand"],
            coupon_id      = coupon.id if coupon else None,
            coupon_code    = coupon.code if coupon else None,
            payment_method = form.payment_method.data,
            notes          = form.notes.data,
            ship_name      = form.ship_name.data,
            ship_address   = form.ship_address.data,
            ship_city      = form.ship_city.data,
            ship_state     = form.ship_state.data,
            ship_zip       = form.ship_zip.data,
            ship_country   = form.ship_country.data,
            ship_phone     = form.ship_phone.data,
        )
        db.session.add(order)
        db.session.flush()  # get order.id

        for ci in items:
            oi = OrderItem(
                order_id    = order.id,
                product_id  = ci.product.id,
                product_name= ci.product.name,
                product_sku = ci.product.sku,
                quantity    = ci.quantity,
                unit_price  = ci.product.price,
                line_total  = ci.line_total,
            )
            db.session.add(oi)
            # Deduct stock
            ci.product.stock      -= ci.quantity
            ci.product.sale_count += ci.quantity
            ci.product.is_new_arrival = False

        # Increment coupon usage
        if coupon:
            coupon.used_count += 1

        # Clear cart
        CartItem.query.filter_by(cart_id=cart.id).delete()
        session.pop("coupon_id", None)

        db.session.commit()

        flash(f"Order #{order.order_number} placed successfully!", "success")
        return redirect(url_for("cart.order_confirmation", order_number=order.order_number))

    return render_template("checkout.html",
        title="Checkout",
        form=form,
        cart=cart,
        items=items,
        totals=totals,
        coupon=coupon,
        addresses=addresses,
        stripe_key=current_app.config["STRIPE_PUBLIC_KEY"],
        paypal_client_id=current_app.config["PAYPAL_CLIENT_ID"],
        razorpay_key=current_app.config["RAZORPAY_KEY_ID"],
    )


# ─── Order Confirmation ──────────────────────────────────────────────────────

@cart_bp.route("/order-confirmation/<order_number>")
@login_required
def order_confirmation(order_number):
    order = Order.query.filter_by(
        order_number=order_number, user_id=current_user.id
    ).first_or_404()
    return render_template("order_confirmation.html",
        title="Order Confirmed", order=order)


# ─── Private Helpers ─────────────────────────────────────────────────────────

def _get_session_coupon():
    coupon_id = session.get("coupon_id")
    if coupon_id:
        return Coupon.query.get(coupon_id)
    return None
