"""
Flask E-Commerce Store - Main Routes Blueprint
Home, product listing, product detail, dashboard,
wishlist, search, static pages, contact, etc.
"""

import json
from flask import (Blueprint, render_template, redirect, url_for, flash,
                   request, abort, jsonify, current_app, session)
from flask_login import login_required, current_user
from sqlalchemy import func

from models import (db, Product, Category, ProductImage, Review,
                    Wishlist, Order, Address, NewsletterSubscriber,
                    ContactMessage, Tag)
from forms import (ReviewForm, AddressForm, EditProfileForm, NewsletterForm,
                   ContactForm, SearchForm)
from utils import (slugify, unique_slug, save_uploaded_file, delete_file,
                   paginate_query, get_or_create_cart, search_products,
                   sanitize_html)

main_bp = Blueprint("main", __name__)


# ─── Home ─────────────────────────────────────────────────────────────────────

@main_bp.route("/")
def home():
    featured   = Product.query.filter_by(is_active=True, is_featured=True).limit(8).all()
    bestsellers = Product.query.filter_by(is_active=True, is_bestseller=True).limit(8).all()
    new_arrivals = Product.query.filter_by(is_active=True, is_new_arrival=True)\
                         .order_by(Product.created_at.desc()).limit(8).all()
    categories = Category.query.filter_by(is_active=True)\
                         .order_by(Category.sort_order).all()
    # Testimonials stored as static data (extend with a DB model if needed)
    testimonials = _sample_testimonials()
    newsletter_form = NewsletterForm()
    return render_template("home.html",
        title="Home",
        featured=featured,
        bestsellers=bestsellers,
        new_arrivals=new_arrivals,
        categories=categories,
        testimonials=testimonials,
        newsletter_form=newsletter_form,
    )


# ─── Newsletter Subscribe ────────────────────────────────────────────────────

@main_bp.route("/newsletter/subscribe", methods=["POST"])
def newsletter_subscribe():
    form = NewsletterForm()
    if form.validate_on_submit():
        email = form.email.data.lower().strip()
        exists = NewsletterSubscriber.query.filter_by(email=email).first()
        if not exists:
            db.session.add(NewsletterSubscriber(email=email))
            db.session.commit()
            flash("Thanks for subscribing!", "success")
        else:
            flash("You are already subscribed.", "info")
    else:
        flash("Please enter a valid email address.", "danger")
    return redirect(request.referrer or url_for("main.home"))


# ─── Products ─────────────────────────────────────────────────────────────────

@main_bp.route("/products")
def products():
    page         = request.args.get("page",     1,    type=int)
    per_page     = current_app.config["PRODUCTS_PER_PAGE"]
    category_slug = request.args.get("category", "")
    sort_by      = request.args.get("sort",     "newest")
    min_price    = request.args.get("min_price", 0,    type=float)
    max_price    = request.args.get("max_price", 99999, type=float)
    min_rating   = request.args.get("rating",   0,    type=float)
    q            = request.args.get("q",        "")

    query = Product.query.filter_by(is_active=True)

    if category_slug:
        cat = Category.query.filter_by(slug=category_slug, is_active=True).first_or_404()
        query = query.filter_by(category_id=cat.id)
    else:
        cat = None

    if q:
        like = f"%{q}%"
        query = query.filter(
            db.or_(Product.name.ilike(like), Product.description.ilike(like))
        )

    query = query.filter(Product.price >= min_price, Product.price <= max_price)

    if min_rating > 0:
        query = query.filter(Product.avg_rating >= min_rating)

    sort_map = {
        "newest":     Product.created_at.desc(),
        "oldest":     Product.created_at.asc(),
        "price_asc":  Product.price.asc(),
        "price_desc": Product.price.desc(),
        "rating":     Product.avg_rating.desc(),
        "popular":    Product.view_count.desc(),
    }
    query = query.order_by(sort_map.get(sort_by, Product.created_at.desc()))

    pagination  = paginate_query(query, page, per_page)
    categories  = Category.query.filter_by(is_active=True).all()

    return render_template("products.html",
        title="Products",
        products=pagination.items,
        pagination=pagination,
        categories=categories,
        current_category=cat,
        sort_by=sort_by,
        min_price=min_price,
        max_price=max_price,
        min_rating=min_rating,
        q=q,
    )


# ─── Product Detail ───────────────────────────────────────────────────────────

@main_bp.route("/product/<slug>")
def product_detail(slug):
    product = Product.query.filter_by(slug=slug, is_active=True).first_or_404()
    product.view_count += 1
    db.session.commit()

    images   = product.images.order_by(ProductImage.sort_order).all()
    reviews  = (product.reviews
                .filter_by(is_approved=True)
                .order_by(Review.created_at.desc())
                .paginate(page=request.args.get("rpage", 1, type=int),
                          per_page=current_app.config["REVIEWS_PER_PAGE"],
                          error_out=False))
    related  = (Product.query
                .filter_by(category_id=product.category_id, is_active=True)
                .filter(Product.id != product.id)
                .limit(6).all())

    # Parse specifications from JSON string if present
    specs = {}
    if product.specifications:
        try:
            specs = json.loads(product.specifications)
        except Exception:
            pass

    review_form = ReviewForm()
    user_review = None
    if current_user.is_authenticated:
        user_review = Review.query.filter_by(
            product_id=product.id, user_id=current_user.id
        ).first()

    # Rating distribution
    dist = {i: 0 for i in range(1, 6)}
    for r in product.reviews.filter_by(is_approved=True).all():
        dist[r.rating] = dist.get(r.rating, 0) + 1

    return render_template("product_detail.html",
        title=product.name,
        product=product,
        images=images,
        reviews=reviews,
        related=related,
        specs=specs,
        review_form=review_form,
        user_review=user_review,
        rating_dist=dist,
    )


# ─── Submit Review ────────────────────────────────────────────────────────────

@main_bp.route("/product/<slug>/review", methods=["POST"])
@login_required
def submit_review(slug):
    product = Product.query.filter_by(slug=slug, is_active=True).first_or_404()
    form = ReviewForm()
    if form.validate_on_submit():
        existing = Review.query.filter_by(product_id=product.id, user_id=current_user.id).first()
        if existing:
            flash("You have already reviewed this product.", "warning")
        else:
            review = Review(
                product_id  =product.id,
                user_id     =current_user.id,
                rating      =form.rating.data,
                title       =form.title.data,
                body        =sanitize_html(form.body.data),
                is_approved =True,  # Auto-approve; set False for moderation
            )
            db.session.add(review)
            db.session.flush()
            product.update_rating()
            db.session.commit()
            flash("Thank you for your review!", "success")
    else:
        flash("Please fill in all required fields.", "danger")
    return redirect(url_for("main.product_detail", slug=slug))


# ─── Search ───────────────────────────────────────────────────────────────────

@main_bp.route("/search")
def search():
    q = request.args.get("q", "").strip()
    if not q:
        return redirect(url_for("main.products"))
    return redirect(url_for("main.products", q=q))


@main_bp.route("/api/search/autocomplete")
def autocomplete():
    q = request.args.get("q", "").strip()
    if len(q) < 2:
        return jsonify([])
    results = search_products(q, limit=8)
    data = [{"id": p.id, "name": p.name, "slug": p.slug,
             "price": float(p.price), "image": p.primary_image} for p in results]
    return jsonify(data)


# ─── Wishlist ─────────────────────────────────────────────────────────────────

@main_bp.route("/wishlist")
@login_required
def wishlist():
    items = (Wishlist.query
             .filter_by(user_id=current_user.id)
             .order_by(Wishlist.added_at.desc())
             .all())
    return render_template("wishlist.html", title="My Wishlist", items=items)


@main_bp.route("/wishlist/toggle/<int:product_id>", methods=["POST"])
@login_required
def wishlist_toggle(product_id):
    product = Product.query.get_or_404(product_id)
    item = Wishlist.query.filter_by(user_id=current_user.id, product_id=product_id).first()
    if item:
        db.session.delete(item)
        db.session.commit()
        return jsonify({"status": "removed", "message": "Removed from wishlist"})
    else:
        db.session.add(Wishlist(user_id=current_user.id, product_id=product_id))
        db.session.commit()
        return jsonify({"status": "added", "message": "Added to wishlist"})


# ─── User Dashboard ───────────────────────────────────────────────────────────

@main_bp.route("/dashboard")
@login_required
def dashboard():
    orders = (Order.query
              .filter_by(user_id=current_user.id)
              .order_by(Order.created_at.desc())
              .limit(5).all())
    wishlist_count = Wishlist.query.filter_by(user_id=current_user.id).count()
    return render_template("dashboard/index.html",
        title="My Dashboard",
        orders=orders,
        wishlist_count=wishlist_count,
    )


@main_bp.route("/dashboard/orders")
@login_required
def my_orders():
    page = request.args.get("page", 1, type=int)
    pagination = paginate_query(
        Order.query.filter_by(user_id=current_user.id)
             .order_by(Order.created_at.desc()),
        page, current_app.config["ORDERS_PER_PAGE"]
    )
    return render_template("dashboard/orders.html",
        title="My Orders", pagination=pagination)


@main_bp.route("/dashboard/order/<int:order_id>")
@login_required
def order_detail(order_id):
    order = Order.query.filter_by(id=order_id, user_id=current_user.id).first_or_404()
    return render_template("dashboard/order_detail.html",
        title=f"Order #{order.order_number}", order=order)


@main_bp.route("/dashboard/order/<int:order_id>/cancel", methods=["POST"])
@login_required
def cancel_order(order_id):
    order = Order.query.filter_by(id=order_id, user_id=current_user.id).first_or_404()
    if order.status in ("pending", "confirmed"):
        order.status = "cancelled"
        # Restore stock
        for item in order.items:
            if item.product:
                item.product.stock += item.quantity
        db.session.commit()
        flash("Order cancelled successfully.", "success")
    else:
        flash("This order cannot be cancelled.", "danger")
    return redirect(url_for("main.order_detail", order_id=order_id))


@main_bp.route("/dashboard/profile", methods=["GET", "POST"])
@login_required
def edit_profile():
    form = EditProfileForm(obj=current_user)
    if form.validate_on_submit():
        # Check username uniqueness excluding self
        existing = User.query.filter_by(username=form.username.data).first()
        from models import User as UserModel
        if existing and existing.id != current_user.id:
            flash("Username already taken.", "danger")
        else:
            current_user.first_name = form.first_name.data.strip()
            current_user.last_name  = form.last_name.data.strip()
            current_user.username   = form.username.data.strip()
            current_user.phone      = form.phone.data.strip() if form.phone.data else None
            if form.avatar.data:
                path = save_uploaded_file(form.avatar.data, "profile_pictures")
                if path:
                    old = current_user.avatar
                    if old and not old.startswith("default"):
                        delete_file(old)
                    current_user.avatar = path
            db.session.commit()
            flash("Profile updated successfully.", "success")
            return redirect(url_for("main.dashboard"))
    return render_template("dashboard/profile.html", form=form, title="Edit Profile")


@main_bp.route("/dashboard/addresses")
@login_required
def addresses():
    addrs = Address.query.filter_by(user_id=current_user.id).all()
    return render_template("dashboard/addresses.html",
        title="Saved Addresses", addresses=addrs)


@main_bp.route("/dashboard/addresses/add", methods=["GET", "POST"])
@login_required
def add_address():
    form = AddressForm()
    if form.validate_on_submit():
        if form.is_default.data:
            Address.query.filter_by(user_id=current_user.id).update({"is_default": False})
        addr = Address(
            user_id      =current_user.id,
            label        =form.label.data,
            full_name    =form.full_name.data,
            phone        =form.phone.data,
            address_line1=form.address_line1.data,
            address_line2=form.address_line2.data,
            city         =form.city.data,
            state        =form.state.data,
            zip_code     =form.zip_code.data,
            country      =form.country.data,
            is_default   =form.is_default.data,
        )
        db.session.add(addr)
        db.session.commit()
        flash("Address saved.", "success")
        return redirect(url_for("main.addresses"))
    return render_template("dashboard/address_form.html",
        form=form, title="Add Address", action="Add")


@main_bp.route("/dashboard/addresses/<int:addr_id>/edit", methods=["GET", "POST"])
@login_required
def edit_address(addr_id):
    addr = Address.query.filter_by(id=addr_id, user_id=current_user.id).first_or_404()
    form = AddressForm(obj=addr)
    if form.validate_on_submit():
        if form.is_default.data:
            Address.query.filter_by(user_id=current_user.id).update({"is_default": False})
        form.populate_obj(addr)
        db.session.commit()
        flash("Address updated.", "success")
        return redirect(url_for("main.addresses"))
    return render_template("dashboard/address_form.html",
        form=form, title="Edit Address", action="Update")


@main_bp.route("/dashboard/addresses/<int:addr_id>/delete", methods=["POST"])
@login_required
def delete_address(addr_id):
    addr = Address.query.filter_by(id=addr_id, user_id=current_user.id).first_or_404()
    db.session.delete(addr)
    db.session.commit()
    flash("Address removed.", "success")
    return redirect(url_for("main.addresses"))


# ─── Static Pages ─────────────────────────────────────────────────────────────

@main_bp.route("/about")
def about():
    return render_template("pages/about.html", title="About Us")


@main_bp.route("/contact", methods=["GET", "POST"])
def contact():
    form = ContactForm()
    if form.validate_on_submit():
        msg = ContactMessage(
            name=form.name.data, email=form.email.data,
            subject=form.subject.data, message=form.message.data,
        )
        db.session.add(msg)
        db.session.commit()
        flash("Your message has been sent. We'll get back to you soon!", "success")
        return redirect(url_for("main.contact"))
    return render_template("pages/contact.html", form=form, title="Contact Us")


@main_bp.route("/faq")
def faq():
    return render_template("pages/faq.html", title="FAQ")


@main_bp.route("/privacy-policy")
def privacy_policy():
    return render_template("pages/privacy.html", title="Privacy Policy")


@main_bp.route("/terms")
def terms():
    return render_template("pages/terms.html", title="Terms & Conditions")


# ─── Error Handlers ───────────────────────────────────────────────────────────

def register_error_handlers(app):
    """
    Register global error handlers.

    For /api/* paths → always returns JSON.
    For all other paths → returns the HTML error template.
    """

    def _is_api(request):
        return request.path.startswith("/api/")

    @app.errorhandler(400)
    def bad_request(e):
        if _is_api(request):
            return jsonify({"success": False, "message": getattr(e, "description", "Bad request."), "errors": []}), 400
        return render_template("errors/404.html", title="Bad Request"), 400

    @app.errorhandler(401)
    def unauthorized(e):
        if _is_api(request):
            return jsonify({"success": False, "message": "Unauthorized. Please provide a valid Bearer token.", "errors": []}), 401
        return render_template("errors/403.html", title="Unauthorized"), 401

    @app.errorhandler(403)
    def forbidden(e):
        if _is_api(request):
            return jsonify({"success": False, "message": "Forbidden. You do not have permission.", "errors": []}), 403
        return render_template("errors/403.html", title="Access Denied"), 403

    @app.errorhandler(404)
    def not_found(e):
        if _is_api(request):
            return jsonify({"success": False, "message": f"API endpoint '{request.path}' not found.", "errors": []}), 404
        return render_template("errors/404.html", title="Page Not Found"), 404

    @app.errorhandler(405)
    def method_not_allowed(e):
        if _is_api(request):
            allowed = getattr(e, "valid_methods", None) or []
            msg = (
                f"Method '{request.method}' is not allowed on '{request.path}'. "
                f"Allowed: {', '.join(sorted(allowed)) if allowed else 'see docs'}."
            )
            return jsonify({"success": False, "message": msg, "errors": []}), 405
        return render_template("errors/404.html", title="Method Not Allowed"), 405

    @app.errorhandler(500)
    def server_error(e):
        if _is_api(request):
            app.logger.exception("HTTP_500 path=%s", request.path)
            return jsonify({"success": False, "message": "Internal server error. Please try again later.", "errors": []}), 500
        return render_template("errors/500.html", title="Server Error"), 500


# ─── Private Helpers ──────────────────────────────────────────────────────────

def _sample_testimonials():
    return [
        {"name": "Sarah Johnson", "avatar": "avatar1.jpg", "rating": 5,
         "text": "Absolutely love this store! Fast shipping and amazing products.",
         "location": "New York, USA"},
        {"name": "Michael Chen", "avatar": "avatar2.jpg", "rating": 5,
         "text": "Best online shopping experience I've had. Great quality products!",
         "location": "San Francisco, USA"},
        {"name": "Emily Davis", "avatar": "avatar3.jpg", "rating": 4,
         "text": "Excellent customer service. Will definitely shop here again.",
         "location": "London, UK"},
        {"name": "Raj Patel", "avatar": "avatar4.jpg", "rating": 5,
         "text": "Superb selection and lightning-fast delivery. Highly recommended!",
         "location": "Mumbai, India"},
    ]
