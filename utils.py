"""
Flask E-Commerce Store - Utility Functions
Helpers for slugs, uploads, emails, pagination, etc.
"""

import os
import re
import uuid
import bleach
from datetime import datetime
from functools import wraps
from werkzeug.utils import secure_filename
from flask import current_app, abort, redirect, url_for, flash
from flask_login import current_user
from models import db, Product, Category, Order


# ─── Slug Generation ──────────────────────────────────────────────────────────

def slugify(text: str) -> str:
    """Convert a string to a URL-friendly slug."""
    text = text.lower().strip()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[\s_-]+", "-", text)
    text = re.sub(r"^-+|-+$", "", text)
    return text


def unique_slug(model, name: str, exclude_id: int = None) -> str:
    """Generate a unique slug for a model, appending a counter if needed."""
    base = slugify(name)
    slug = base
    counter = 1
    while True:
        q = model.query.filter_by(slug=slug)
        if exclude_id:
            q = q.filter(model.id != exclude_id)
        if not q.first():
            return slug
        slug = f"{base}-{counter}"
        counter += 1


# ─── File Upload ──────────────────────────────────────────────────────────────

def allowed_file(filename: str) -> bool:
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    return ext in current_app.config["ALLOWED_EXTENSIONS"]


def save_uploaded_file(file_storage, subfolder: str = "products") -> str | None:
    """Save an uploaded file; return the relative path or None on failure."""
    if not file_storage or not file_storage.filename:
        return None
    if not allowed_file(file_storage.filename):
        return None

    filename    = secure_filename(file_storage.filename)
    ext         = filename.rsplit(".", 1)[-1].lower()
    unique_name = f"{uuid.uuid4().hex}.{ext}"
    upload_dir  = os.path.join(current_app.config["UPLOAD_FOLDER"], subfolder)
    os.makedirs(upload_dir, exist_ok=True)
    save_path = os.path.join(upload_dir, unique_name)
    file_storage.save(save_path)
    return f"uploads/{subfolder}/{unique_name}"


def delete_file(relative_path: str):
    """Delete a previously-uploaded file from the filesystem."""
    if not relative_path or relative_path.startswith("default"):
        return
    full = os.path.join(current_app.static_folder, relative_path)
    if os.path.isfile(full):
        os.remove(full)


# ─── Sanitize HTML ────────────────────────────────────────────────────────────

ALLOWED_TAGS   = ["p","br","b","strong","i","em","u","ul","ol","li","h2","h3","h4","blockquote"]
ALLOWED_ATTRS  = {}


def sanitize_html(html: str) -> str:
    """Strip dangerous tags from user-supplied HTML."""
    return bleach.clean(html, tags=ALLOWED_TAGS, attributes=ALLOWED_ATTRS, strip=True)


# ─── Decorators ───────────────────────────────────────────────────────────────

def admin_required(f):
    """Decorator: restrict a view to admin users."""
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            abort(403)
        return f(*args, **kwargs)
    return decorated


def verified_required(f):
    """Decorator: require email verification."""
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_verified:
            flash("Please verify your email address first.", "warning")
            return redirect(url_for("auth.unverified"))
        return f(*args, **kwargs)
    return decorated


# ─── Pagination Helper ────────────────────────────────────────────────────────

def paginate_query(query, page: int, per_page: int):
    """Return a SQLAlchemy Pagination object."""
    return query.paginate(page=page, per_page=per_page, error_out=False)


# ─── Cart Helpers ─────────────────────────────────────────────────────────────

def get_or_create_cart(user):
    """Fetch or create a Cart for the given user."""
    from models import Cart
    if user.cart is None:
        cart = Cart(user_id=user.id)
        db.session.add(cart)
        db.session.commit()
        return cart
    return user.cart


def cart_item_count(user) -> int:
    """Return total item quantity in user's cart."""
    if user.is_authenticated and user.cart:
        return user.cart.item_count
    return 0


# ─── Order Calculations ───────────────────────────────────────────────────────

def calculate_order_totals(cart, coupon=None, shipping_method="standard"):
    """Return a dict with subtotal, tax, shipping, discount, grand_total."""
    cfg       = current_app.config
    subtotal  = float(cart.subtotal)
    tax       = round(subtotal * cfg["TAX_RATE"], 2)

    if subtotal >= cfg["FREE_SHIPPING_THRESHOLD"]:
        shipping = 0.0
    elif shipping_method == "express":
        shipping = cfg["EXPRESS_SHIPPING"]
    else:
        shipping = cfg["STANDARD_SHIPPING"]

    discount = 0.0
    if coupon:
        valid, msg = coupon.is_valid(subtotal)
        if valid:
            discount = coupon.calculate_discount(subtotal)

    grand = round(subtotal + tax + shipping - discount, 2)
    return {
        "subtotal":  round(subtotal, 2),
        "tax":       tax,
        "shipping":  shipping,
        "discount":  discount,
        "grand":     grand,
    }


# ─── Search ───────────────────────────────────────────────────────────────────

def search_products(query_str: str, limit: int = 10):
    """Simple full-text search using SQL LIKE."""
    q = f"%{query_str}%"
    return (Product.query
            .filter(Product.is_active == True)
            .filter(
                db.or_(
                    Product.name.ilike(q),
                    Product.description.ilike(q),
                    Product.short_desc.ilike(q),
                )
            )
            .limit(limit)
            .all())


# ─── Dashboard Analytics ──────────────────────────────────────────────────────

def get_dashboard_stats():
    """Aggregate stats for the admin dashboard."""
    from models import User, Order, OrderItem
    from sqlalchemy import func

    total_users    = User.query.count()
    total_products = Product.query.count()
    total_orders   = Order.query.count()
    total_revenue  = db.session.query(func.sum(Order.grand_total)).filter(
        Order.status.notin_(["cancelled","refunded"])
    ).scalar() or 0

    # Last 30 days
    thirty_ago = datetime.utcnow().replace(day=max(1, datetime.utcnow().day - 30))
    recent_orders = (Order.query
                     .filter(Order.created_at >= thirty_ago)
                     .order_by(Order.created_at.desc())
                     .limit(10)
                     .all())

    # Top products by sale count
    top_products = (Product.query
                    .order_by(Product.sale_count.desc())
                    .limit(5).all())

    return {
        "total_users":    total_users,
        "total_products": total_products,
        "total_orders":   total_orders,
        "total_revenue":  float(total_revenue),
        "recent_orders":  recent_orders,
        "top_products":   top_products,
    }


# ─── Template Filters ─────────────────────────────────────────────────────────

def register_template_filters(app):
    """Register custom Jinja2 filters."""

    @app.template_filter("currency")
    def currency_filter(value):
        symbol = app.config.get("STORE_CURRENCY_SYMBOL", "$")
        return f"{symbol}{float(value):,.2f}"

    @app.template_filter("timeago")
    def timeago_filter(dt):
        if not dt:
            return ""
        diff = datetime.utcnow() - dt
        seconds = int(diff.total_seconds())
        if seconds < 60:
            return "just now"
        elif seconds < 3600:
            return f"{seconds // 60}m ago"
        elif seconds < 86400:
            return f"{seconds // 3600}h ago"
        else:
            return dt.strftime("%b %d, %Y")

    @app.template_filter("stars")
    def stars_filter(rating):
        full  = int(rating)
        half  = 1 if (rating - full) >= 0.5 else 0
        empty = 5 - full - half
        return {"full": full, "half": half, "empty": empty}

    @app.template_global("cart_count")
    def cart_count_global():
        if current_user.is_authenticated:
            return cart_item_count(current_user)
        return 0

    @app.template_global("wishlist_ids")
    def wishlist_ids_global():
        from models import Wishlist
        if current_user.is_authenticated:
            rows = Wishlist.query.filter_by(user_id=current_user.id).with_entities(Wishlist.product_id).all()
            return {r[0] for r in rows}
        return set()
