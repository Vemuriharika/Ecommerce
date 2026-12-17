"""
Flask E-Commerce Store - Admin Blueprint
Full admin panel: dashboard, products, categories, orders, users, coupons, reviews.
"""

from flask import (Blueprint, render_template, redirect, url_for,
                   flash, request, jsonify, current_app)
from flask_login import login_required
from sqlalchemy import func

from models import (db, User, Product, ProductImage, Category,
                    Order, Review, Coupon, ContactMessage, Tag)
from forms import (ProductForm, CategoryForm, CouponAdminForm, OrderStatusForm)
from utils import (admin_required, save_uploaded_file, delete_file,
                   unique_slug, paginate_query, get_dashboard_stats)

import json

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


# ─── Dashboard ────────────────────────────────────────────────────────────────

@admin_bp.route("/")
@login_required
@admin_required
def dashboard():
    stats = get_dashboard_stats()
    return render_template("admin/dashboard.html", title="Admin Dashboard", **stats)


# ─── Products ─────────────────────────────────────────────────────────────────

@admin_bp.route("/products")
@login_required
@admin_required
def products():
    page = request.args.get("page", 1, type=int)
    q    = request.args.get("q", "")
    query = Product.query
    if q:
        query = query.filter(Product.name.ilike(f"%{q}%"))
    pagination = paginate_query(query.order_by(Product.created_at.desc()), page, 20)
    return render_template("admin/products.html",
        title="Manage Products", pagination=pagination, q=q)


@admin_bp.route("/products/add", methods=["GET", "POST"])
@login_required
@admin_required
def add_product():
    form = ProductForm()
    form.category_id.choices = [(c.id, c.name) for c in Category.query.filter_by(is_active=True).all()]

    if form.validate_on_submit():
        product = Product(
            name         =form.name.data.strip(),
            slug         =unique_slug(Product, form.name.data),
            short_desc   =form.short_desc.data,
            description  =form.description.data,
            specifications=form.specifications.data,
            category_id  =form.category_id.data,
            price        =form.price.data,
            compare_price=form.compare_price.data,
            cost_price   =form.cost_price.data,
            sku          =form.sku.data,
            stock        =form.stock.data,
            weight       =form.weight.data or 0,
            is_active    =form.is_active.data,
            is_featured  =form.is_featured.data,
            is_bestseller=form.is_bestseller.data,
            is_new_arrival=form.is_new_arrival.data,
        )
        db.session.add(product)
        db.session.flush()

        # Handle uploaded images
        _save_product_images(request.files.getlist("images"), product)
        db.session.commit()
        flash(f"Product '{product.name}' created.", "success")
        return redirect(url_for("admin.products"))

    return render_template("admin/product_form.html", form=form, title="Add Product", action="Add")


@admin_bp.route("/products/<int:product_id>/edit", methods=["GET", "POST"])
@login_required
@admin_required
def edit_product(product_id):
    product = Product.query.get_or_404(product_id)
    form = ProductForm(obj=product)
    form.category_id.choices = [(c.id, c.name) for c in Category.query.filter_by(is_active=True).all()]

    if form.validate_on_submit():
        product.name          = form.name.data.strip()
        product.slug          = unique_slug(Product, form.name.data, exclude_id=product.id)
        product.short_desc    = form.short_desc.data
        product.description   = form.description.data
        product.specifications = form.specifications.data
        product.category_id   = form.category_id.data
        product.price         = form.price.data
        product.compare_price = form.compare_price.data
        product.cost_price    = form.cost_price.data
        product.sku           = form.sku.data
        product.stock         = form.stock.data
        product.weight        = form.weight.data or 0
        product.is_active     = form.is_active.data
        product.is_featured   = form.is_featured.data
        product.is_bestseller = form.is_bestseller.data
        product.is_new_arrival = form.is_new_arrival.data

        new_images = request.files.getlist("images")
        if new_images and new_images[0].filename:
            _save_product_images(new_images, product)

        db.session.commit()
        flash("Product updated.", "success")
        return redirect(url_for("admin.products"))

    return render_template("admin/product_form.html",
        form=form, product=product, title="Edit Product", action="Update")


@admin_bp.route("/products/<int:product_id>/delete", methods=["POST"])
@login_required
@admin_required
def delete_product(product_id):
    product = Product.query.get_or_404(product_id)
    for img in product.images.all():
        delete_file(img.image_url)
    db.session.delete(product)
    db.session.commit()
    flash("Product deleted.", "success")
    return redirect(url_for("admin.products"))


@admin_bp.route("/products/<int:product_id>/image/<int:image_id>/delete", methods=["POST"])
@login_required
@admin_required
def delete_product_image(product_id, image_id):
    img = ProductImage.query.filter_by(id=image_id, product_id=product_id).first_or_404()
    delete_file(img.image_url)
    db.session.delete(img)
    db.session.commit()
    return jsonify({"success": True})


# ─── Categories ───────────────────────────────────────────────────────────────

@admin_bp.route("/categories")
@login_required
@admin_required
def categories():
    cats = Category.query.order_by(Category.sort_order).all()
    return render_template("admin/categories.html", title="Manage Categories", categories=cats)


@admin_bp.route("/categories/add", methods=["GET", "POST"])
@login_required
@admin_required
def add_category():
    form = CategoryForm()
    if form.validate_on_submit():
        img_path = None
        if form.image.data:
            img_path = save_uploaded_file(form.image.data, "categories")
        cat = Category(
            name       =form.name.data.strip(),
            slug       =unique_slug(Category, form.name.data),
            description=form.description.data,
            icon       =form.icon.data or "bi-grid",
            is_active  =form.is_active.data,
            sort_order =form.sort_order.data or 0,
            image      =img_path or "category_default.jpg",
        )
        db.session.add(cat)
        db.session.commit()
        flash("Category added.", "success")
        return redirect(url_for("admin.categories"))
    return render_template("admin/category_form.html", form=form, title="Add Category", action="Add")


@admin_bp.route("/categories/<int:cat_id>/edit", methods=["GET", "POST"])
@login_required
@admin_required
def edit_category(cat_id):
    cat  = Category.query.get_or_404(cat_id)
    form = CategoryForm(obj=cat)
    if form.validate_on_submit():
        cat.name       = form.name.data.strip()
        cat.slug       = unique_slug(Category, form.name.data, exclude_id=cat.id)
        cat.description= form.description.data
        cat.icon       = form.icon.data or "bi-grid"
        cat.is_active  = form.is_active.data
        cat.sort_order = form.sort_order.data or 0
        if form.image.data:
            path = save_uploaded_file(form.image.data, "categories")
            if path:
                cat.image = path
        db.session.commit()
        flash("Category updated.", "success")
        return redirect(url_for("admin.categories"))
    return render_template("admin/category_form.html",
        form=form, category=cat, title="Edit Category", action="Update")


@admin_bp.route("/categories/<int:cat_id>/delete", methods=["POST"])
@login_required
@admin_required
def delete_category(cat_id):
    cat = Category.query.get_or_404(cat_id)
    if cat.products.count() > 0:
        flash("Cannot delete a category that has products.", "danger")
    else:
        db.session.delete(cat)
        db.session.commit()
        flash("Category deleted.", "success")
    return redirect(url_for("admin.categories"))


# ─── Orders ──────────────────────────────────────────────────────────────────

@admin_bp.route("/orders")
@login_required
@admin_required
def orders():
    page   = request.args.get("page", 1, type=int)
    status = request.args.get("status", "")
    query  = Order.query
    if status:
        query = query.filter_by(status=status)
    pagination = paginate_query(query.order_by(Order.created_at.desc()), page, 20)
    return render_template("admin/orders.html",
        title="Manage Orders", pagination=pagination, status_filter=status)


@admin_bp.route("/orders/<int:order_id>", methods=["GET", "POST"])
@login_required
@admin_required
def order_detail(order_id):
    order = Order.query.get_or_404(order_id)
    form  = OrderStatusForm(obj=order)
    if form.validate_on_submit():
        order.status          = form.status.data
        order.tracking_number = form.tracking_number.data
        db.session.commit()
        flash("Order updated.", "success")
        return redirect(url_for("admin.order_detail", order_id=order_id))
    return render_template("admin/order_detail.html",
        title=f"Order #{order.order_number}", order=order, form=form)


# ─── Users ────────────────────────────────────────────────────────────────────

@admin_bp.route("/users")
@login_required
@admin_required
def users():
    page  = request.args.get("page", 1, type=int)
    q     = request.args.get("q", "")
    query = User.query
    if q:
        like = f"%{q}%"
        query = query.filter(
            db.or_(User.email.ilike(like), User.username.ilike(like),
                   User.first_name.ilike(like), User.last_name.ilike(like))
        )
    pagination = paginate_query(query.order_by(User.created_at.desc()), page, 20)
    return render_template("admin/users.html",
        title="Manage Users", pagination=pagination, q=q)


@admin_bp.route("/users/<int:user_id>/toggle-active", methods=["POST"])
@login_required
@admin_required
def toggle_user_active(user_id):
    user = User.query.get_or_404(user_id)
    if user.is_admin:
        return jsonify({"success": False, "message": "Cannot deactivate admin."})
    user.is_active = not user.is_active
    db.session.commit()
    return jsonify({"success": True, "is_active": user.is_active})


@admin_bp.route("/users/<int:user_id>/toggle-admin", methods=["POST"])
@login_required
@admin_required
def toggle_admin(user_id):
    user = User.query.get_or_404(user_id)
    user.is_admin = not user.is_admin
    db.session.commit()
    flash(f"{'Admin granted' if user.is_admin else 'Admin revoked'} for {user.email}.", "success")
    return redirect(url_for("admin.users"))


# ─── Coupons ─────────────────────────────────────────────────────────────────

@admin_bp.route("/coupons")
@login_required
@admin_required
def coupons():
    coupons_list = Coupon.query.order_by(Coupon.created_at.desc()).all()
    return render_template("admin/coupons.html", title="Manage Coupons", coupons=coupons_list)


@admin_bp.route("/coupons/add", methods=["GET", "POST"])
@login_required
@admin_required
def add_coupon():
    form = CouponAdminForm()
    if form.validate_on_submit():
        coupon = Coupon(
            code          =form.code.data.strip().upper(),
            description   =form.description.data,
            coupon_type   =form.coupon_type.data,
            discount_value=form.discount_value.data,
            min_order     =form.min_order.data or 0,
            max_discount  =form.max_discount.data,
            usage_limit   =form.usage_limit.data or 100,
            is_active     =form.is_active.data,
        )
        db.session.add(coupon)
        db.session.commit()
        flash("Coupon created.", "success")
        return redirect(url_for("admin.coupons"))
    return render_template("admin/coupon_form.html", form=form, title="Add Coupon", action="Add")


@admin_bp.route("/coupons/<int:coupon_id>/edit", methods=["GET", "POST"])
@login_required
@admin_required
def edit_coupon(coupon_id):
    coupon = Coupon.query.get_or_404(coupon_id)
    form   = CouponAdminForm(obj=coupon)
    if form.validate_on_submit():
        form.populate_obj(coupon)
        coupon.code = coupon.code.upper()
        db.session.commit()
        flash("Coupon updated.", "success")
        return redirect(url_for("admin.coupons"))
    return render_template("admin/coupon_form.html",
        form=form, coupon=coupon, title="Edit Coupon", action="Update")


@admin_bp.route("/coupons/<int:coupon_id>/delete", methods=["POST"])
@login_required
@admin_required
def delete_coupon(coupon_id):
    coupon = Coupon.query.get_or_404(coupon_id)
    db.session.delete(coupon)
    db.session.commit()
    flash("Coupon deleted.", "success")
    return redirect(url_for("admin.coupons"))


# ─── Reviews ─────────────────────────────────────────────────────────────────

@admin_bp.route("/reviews")
@login_required
@admin_required
def reviews():
    page  = request.args.get("page", 1, type=int)
    approved = request.args.get("approved", "")
    query = Review.query
    if approved == "1":
        query = query.filter_by(is_approved=True)
    elif approved == "0":
        query = query.filter_by(is_approved=False)
    pagination = paginate_query(query.order_by(Review.created_at.desc()), page, 20)
    return render_template("admin/reviews.html",
        title="Manage Reviews", pagination=pagination, approved=approved)


@admin_bp.route("/reviews/<int:review_id>/approve", methods=["POST"])
@login_required
@admin_required
def approve_review(review_id):
    review = Review.query.get_or_404(review_id)
    review.is_approved = True
    review.product.update_rating()
    db.session.commit()
    return jsonify({"success": True})


@admin_bp.route("/reviews/<int:review_id>/delete", methods=["POST"])
@login_required
@admin_required
def delete_review(review_id):
    review = Review.query.get_or_404(review_id)
    product = review.product
    db.session.delete(review)
    db.session.flush()
    product.update_rating()
    db.session.commit()
    flash("Review deleted.", "success")
    return redirect(url_for("admin.reviews"))


# ─── Analytics ────────────────────────────────────────────────────────────────

@admin_bp.route("/analytics")
@login_required
@admin_required
def analytics():
    from models import OrderItem
    # Revenue per month (last 6 months)
    revenue_data = (db.session.query(
            func.strftime("%Y-%m", Order.created_at).label("month"),
            func.sum(Order.grand_total).label("revenue")
        )
        .filter(Order.status.notin_(["cancelled","refunded"]))
        .group_by("month")
        .order_by("month")
        .limit(6)
        .all()
    )
    # Top categories
    top_cats = (db.session.query(
            Category.name, func.sum(OrderItem.quantity).label("sold")
        )
        .join(Product, Product.category_id == Category.id)
        .join(OrderItem, OrderItem.product_id == Product.id)
        .group_by(Category.name)
        .order_by(func.sum(OrderItem.quantity).desc())
        .limit(5)
        .all()
    )
    return render_template("admin/analytics.html",
        title="Analytics",
        revenue_data=revenue_data,
        top_cats=top_cats,
    )


# ─── Private Helpers ─────────────────────────────────────────────────────────

def _save_product_images(file_list, product):
    """Save uploaded product images and link to the product."""
    has_primary = product.images.filter_by(is_primary=True).first() is not None
    for i, f in enumerate(file_list):
        if not f or not f.filename:
            continue
        path = save_uploaded_file(f, "products")
        if path:
            img = ProductImage(
                product_id =product.id,
                image_url  =path,
                alt_text   =product.name,
                is_primary =not has_primary and i == 0,
                sort_order =i,
            )
            db.session.add(img)
            if not has_primary and i == 0:
                has_primary = True
