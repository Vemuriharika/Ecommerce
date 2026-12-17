"""
Flask E-Commerce Store - Database Models
All SQLAlchemy ORM models for the application.
"""

from datetime import datetime, timezone
from decimal import Decimal
import secrets
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from flask_bcrypt import Bcrypt
from sqlalchemy import event

db = SQLAlchemy()
bcrypt = Bcrypt()


# ─── Helper: UTC now ──────────────────────────────────────────────────────────
def utcnow():
    return datetime.now(timezone.utc).replace(tzinfo=None)


# ─── Association Tables ───────────────────────────────────────────────────────

# Product ↔ Tag  (many-to-many)
product_tags = db.Table(
    "product_tags",
    db.Column("product_id", db.Integer, db.ForeignKey("products.id"), primary_key=True),
    db.Column("tag_id",     db.Integer, db.ForeignKey("tags.id"),     primary_key=True),
)


# ─── User Model ───────────────────────────────────────────────────────────────

class User(UserMixin, db.Model):
    """Site user — customers and admins."""
    __tablename__ = "users"

    id            = db.Column(db.Integer,     primary_key=True)
    username      = db.Column(db.String(80),  unique=True, nullable=False)
    email         = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    first_name    = db.Column(db.String(50),  nullable=False)
    last_name     = db.Column(db.String(50),  nullable=False)
    phone         = db.Column(db.String(20))
    avatar        = db.Column(db.String(200), default="default_avatar.png")
    is_admin      = db.Column(db.Boolean,     default=False)
    is_active     = db.Column(db.Boolean,     default=True)
    is_verified   = db.Column(db.Boolean,     default=False)
    verify_token  = db.Column(db.String(100))
    reset_token   = db.Column(db.String(100))
    reset_expires = db.Column(db.DateTime)
    created_at    = db.Column(db.DateTime,    default=utcnow)
    updated_at    = db.Column(db.DateTime,    default=utcnow, onupdate=utcnow)
    last_login    = db.Column(db.DateTime)

    # Relationships
    addresses      = db.relationship("Address",   backref="user",  lazy="dynamic", cascade="all, delete-orphan")
    orders         = db.relationship("Order",     backref="user",  lazy="dynamic", cascade="all, delete-orphan")
    reviews        = db.relationship("Review",    backref="user",  lazy="dynamic", cascade="all, delete-orphan")
    cart           = db.relationship("Cart",      backref="user",  uselist=False,  cascade="all, delete-orphan")
    wishlist_items = db.relationship("Wishlist",  backref="user",  lazy="dynamic", cascade="all, delete-orphan")

    def set_password(self, password: str):
        self.password_hash = bcrypt.generate_password_hash(password).decode("utf-8")

    def check_password(self, password: str) -> bool:
        return bcrypt.check_password_hash(self.password_hash, password)

    def generate_verify_token(self) -> str:
        self.verify_token = secrets.token_urlsafe(32)
        return self.verify_token

    def generate_reset_token(self) -> str:
        from datetime import timedelta
        self.reset_token   = secrets.token_urlsafe(32)
        self.reset_expires = utcnow() + timedelta(hours=1)
        return self.reset_token

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}".strip()

    @property
    def avatar_url(self) -> str:
        """
        Return the static-relative path for use with url_for('static', filename=…).

        Rules:
          - If avatar column is empty, None, or starts with 'default'
            → use the bundled default-avatar.png
          - Otherwise the column already holds a relative path like
            'uploads/profile_pictures/<uuid>.png' written by save_uploaded_file()
        """
        if self.avatar and not self.avatar.startswith("default"):
            return self.avatar                      # e.g. uploads/profile_pictures/abc.png
        return "images/default-avatar.png"          # static/images/default-avatar.png

    def __repr__(self):
        return f"<User {self.email}>"


# ─── Category Model ───────────────────────────────────────────────────────────

class Category(db.Model):
    __tablename__ = "categories"

    id          = db.Column(db.Integer,     primary_key=True)
    name        = db.Column(db.String(100), unique=True, nullable=False)
    slug        = db.Column(db.String(120), unique=True, nullable=False)
    description = db.Column(db.Text)
    image       = db.Column(db.String(200), default="category_default.jpg")
    icon        = db.Column(db.String(60),  default="bi-grid")  # Bootstrap Icon class
    is_active   = db.Column(db.Boolean,     default=True)
    sort_order  = db.Column(db.Integer,     default=0)
    created_at  = db.Column(db.DateTime,    default=utcnow)

    products = db.relationship("Product", backref="category", lazy="dynamic")

    def __repr__(self):
        return f"<Category {self.name}>"


# ─── Tag Model ────────────────────────────────────────────────────────────────

class Tag(db.Model):
    __tablename__ = "tags"

    id   = db.Column(db.Integer,    primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    slug = db.Column(db.String(60), unique=True, nullable=False)

    def __repr__(self):
        return f"<Tag {self.name}>"


# ─── Product Model ────────────────────────────────────────────────────────────

class Product(db.Model):
    __tablename__ = "products"

    id            = db.Column(db.Integer,      primary_key=True)
    name          = db.Column(db.String(200),  nullable=False)
    slug          = db.Column(db.String(220),  unique=True, nullable=False)
    description   = db.Column(db.Text,         nullable=False)
    short_desc    = db.Column(db.String(500))
    specifications = db.Column(db.Text)         # JSON string
    category_id   = db.Column(db.Integer,      db.ForeignKey("categories.id"), nullable=False)
    price         = db.Column(db.Numeric(10,2), nullable=False)
    compare_price = db.Column(db.Numeric(10,2))  # Original/MRP price
    cost_price    = db.Column(db.Numeric(10,2))  # Purchase cost (admin only)
    sku           = db.Column(db.String(100),   unique=True)
    stock         = db.Column(db.Integer,       default=0)
    low_stock_threshold = db.Column(db.Integer, default=5)
    weight        = db.Column(db.Float,         default=0.0)  # kg
    is_active     = db.Column(db.Boolean,       default=True)
    is_featured   = db.Column(db.Boolean,       default=False)
    is_bestseller = db.Column(db.Boolean,       default=False)
    is_new_arrival = db.Column(db.Boolean,      default=True)
    avg_rating    = db.Column(db.Float,         default=0.0)
    review_count  = db.Column(db.Integer,       default=0)
    view_count    = db.Column(db.Integer,       default=0)
    sale_count    = db.Column(db.Integer,       default=0)
    created_at    = db.Column(db.DateTime,      default=utcnow)
    updated_at    = db.Column(db.DateTime,      default=utcnow, onupdate=utcnow)

    # Relationships
    images        = db.relationship("ProductImage", backref="product",   lazy="dynamic", cascade="all, delete-orphan")
    reviews       = db.relationship("Review",       backref="product",   lazy="dynamic", cascade="all, delete-orphan")
    cart_items    = db.relationship("CartItem",     backref="product",   lazy="dynamic")
    order_items   = db.relationship("OrderItem",    backref="product",   lazy="dynamic")
    wishlist_items = db.relationship("Wishlist",    backref="product",   lazy="dynamic")
    tags          = db.relationship("Tag", secondary=product_tags, backref="products", lazy="subquery")

    @property
    def primary_image(self):
        img = self.images.filter_by(is_primary=True).first()
        return img.image_url if img else "images/products/default-product.svg"

    @property
    def discount_percent(self):
        if self.compare_price and self.compare_price > self.price:
            return int(((self.compare_price - self.price) / self.compare_price) * 100)
        return 0

    @property
    def in_stock(self):
        return self.stock > 0

    @property
    def low_stock(self):
        return 0 < self.stock <= self.low_stock_threshold

    def update_rating(self):
        """Recalculate avg rating from approved reviews."""
        reviews = self.reviews.filter_by(is_approved=True).all()
        if reviews:
            self.avg_rating   = round(sum(r.rating for r in reviews) / len(reviews), 1)
            self.review_count = len(reviews)
        else:
            self.avg_rating   = 0.0
            self.review_count = 0

    def __repr__(self):
        return f"<Product {self.name}>"


# ─── Product Image ────────────────────────────────────────────────────────────

class ProductImage(db.Model):
    __tablename__ = "product_images"

    id         = db.Column(db.Integer,     primary_key=True)
    product_id = db.Column(db.Integer,     db.ForeignKey("products.id"), nullable=False)
    image_url  = db.Column(db.String(200), nullable=False)
    alt_text   = db.Column(db.String(200))
    is_primary = db.Column(db.Boolean,     default=False)
    sort_order = db.Column(db.Integer,     default=0)


# ─── Cart & CartItem ──────────────────────────────────────────────────────────

class Cart(db.Model):
    __tablename__ = "carts"

    id         = db.Column(db.Integer,  primary_key=True)
    user_id    = db.Column(db.Integer,  db.ForeignKey("users.id"), unique=True, nullable=False)
    created_at = db.Column(db.DateTime, default=utcnow)
    updated_at = db.Column(db.DateTime, default=utcnow, onupdate=utcnow)

    items = db.relationship("CartItem", backref="cart", lazy="dynamic", cascade="all, delete-orphan")

    @property
    def item_count(self):
        return sum(item.quantity for item in self.items)

    @property
    def subtotal(self):
        return sum(item.line_total for item in self.items)


class CartItem(db.Model):
    __tablename__ = "cart_items"

    id         = db.Column(db.Integer,  primary_key=True)
    cart_id    = db.Column(db.Integer,  db.ForeignKey("carts.id"),    nullable=False)
    product_id = db.Column(db.Integer,  db.ForeignKey("products.id"), nullable=False)
    quantity   = db.Column(db.Integer,  default=1, nullable=False)
    added_at   = db.Column(db.DateTime, default=utcnow)

    __table_args__ = (db.UniqueConstraint("cart_id", "product_id"),)

    @property
    def line_total(self):
        return float(self.product.price) * self.quantity


# ─── Order & OrderItem ────────────────────────────────────────────────────────

class Order(db.Model):
    __tablename__ = "orders"

    STATUS_CHOICES = ["pending", "confirmed", "processing", "shipped", "delivered", "cancelled", "refunded"]

    id              = db.Column(db.Integer,      primary_key=True)
    order_number    = db.Column(db.String(20),   unique=True, nullable=False)
    user_id         = db.Column(db.Integer,      db.ForeignKey("users.id"), nullable=False)
    status          = db.Column(db.String(20),   default="pending")
    subtotal        = db.Column(db.Numeric(10,2), nullable=False)
    tax_amount      = db.Column(db.Numeric(10,2), default=0)
    shipping_cost   = db.Column(db.Numeric(10,2), default=0)
    discount_amount = db.Column(db.Numeric(10,2), default=0)
    grand_total     = db.Column(db.Numeric(10,2), nullable=False)
    coupon_id       = db.Column(db.Integer,       db.ForeignKey("coupons.id"))
    coupon_code     = db.Column(db.String(50))
    payment_method  = db.Column(db.String(50),    default="cod")
    payment_status  = db.Column(db.String(20),    default="pending")
    payment_id      = db.Column(db.String(200))   # Gateway transaction ID
    notes           = db.Column(db.Text)
    tracking_number = db.Column(db.String(100))
    # Shipping address snapshot (denormalized for order history)
    ship_name       = db.Column(db.String(100))
    ship_address    = db.Column(db.String(300))
    ship_city       = db.Column(db.String(100))
    ship_state      = db.Column(db.String(100))
    ship_zip        = db.Column(db.String(20))
    ship_country    = db.Column(db.String(100))
    ship_phone      = db.Column(db.String(20))
    created_at      = db.Column(db.DateTime,      default=utcnow)
    updated_at      = db.Column(db.DateTime,      default=utcnow, onupdate=utcnow)

    items  = db.relationship("OrderItem", backref="order", lazy="dynamic", cascade="all, delete-orphan")
    coupon = db.relationship("Coupon",    backref="orders", foreign_keys=[coupon_id])

    @staticmethod
    def generate_order_number():
        import random, string
        prefix = "ORD"
        suffix = "".join(random.choices(string.ascii_uppercase + string.digits, k=8))
        return f"{prefix}{suffix}"

    @property
    def status_badge(self):
        mapping = {
            "pending":    "warning",
            "confirmed":  "info",
            "processing": "primary",
            "shipped":    "info",
            "delivered":  "success",
            "cancelled":  "danger",
            "refunded":   "secondary",
        }
        return mapping.get(self.status, "secondary")

    def __repr__(self):
        return f"<Order {self.order_number}>"


class OrderItem(db.Model):
    __tablename__ = "order_items"

    id          = db.Column(db.Integer,      primary_key=True)
    order_id    = db.Column(db.Integer,      db.ForeignKey("orders.id"),   nullable=False)
    product_id  = db.Column(db.Integer,      db.ForeignKey("products.id"), nullable=False)
    product_name = db.Column(db.String(200), nullable=False)  # Snapshot
    product_sku = db.Column(db.String(100))
    quantity    = db.Column(db.Integer,      nullable=False)
    unit_price  = db.Column(db.Numeric(10,2), nullable=False)
    line_total  = db.Column(db.Numeric(10,2), nullable=False)


# ─── Wishlist ─────────────────────────────────────────────────────────────────

class Wishlist(db.Model):
    __tablename__ = "wishlists"

    id         = db.Column(db.Integer,  primary_key=True)
    user_id    = db.Column(db.Integer,  db.ForeignKey("users.id"),    nullable=False)
    product_id = db.Column(db.Integer,  db.ForeignKey("products.id"), nullable=False)
    added_at   = db.Column(db.DateTime, default=utcnow)

    __table_args__ = (db.UniqueConstraint("user_id", "product_id"),)


# ─── Review ───────────────────────────────────────────────────────────────────

class Review(db.Model):
    __tablename__ = "reviews"

    id          = db.Column(db.Integer,  primary_key=True)
    product_id  = db.Column(db.Integer,  db.ForeignKey("products.id"), nullable=False)
    user_id     = db.Column(db.Integer,  db.ForeignKey("users.id"),    nullable=False)
    rating      = db.Column(db.Integer,  nullable=False)  # 1-5
    title       = db.Column(db.String(200))
    body        = db.Column(db.Text,     nullable=False)
    is_approved = db.Column(db.Boolean,  default=False)
    is_verified = db.Column(db.Boolean,  default=False)  # Verified purchase
    helpful_votes = db.Column(db.Integer, default=0)
    created_at  = db.Column(db.DateTime, default=utcnow)

    __table_args__ = (db.UniqueConstraint("product_id", "user_id"),)


# ─── Coupon ───────────────────────────────────────────────────────────────────

class Coupon(db.Model):
    __tablename__ = "coupons"

    TYPE_PERCENTAGE = "percentage"
    TYPE_FIXED      = "fixed"

    id             = db.Column(db.Integer,      primary_key=True)
    code           = db.Column(db.String(50),   unique=True, nullable=False)
    description    = db.Column(db.String(200))
    coupon_type    = db.Column(db.String(20),   default="percentage")
    discount_value = db.Column(db.Numeric(10,2), nullable=False)
    min_order      = db.Column(db.Numeric(10,2), default=0)
    max_discount   = db.Column(db.Numeric(10,2))  # Cap for % coupons
    usage_limit    = db.Column(db.Integer,       default=100)
    used_count     = db.Column(db.Integer,       default=0)
    is_active      = db.Column(db.Boolean,       default=True)
    expires_at     = db.Column(db.DateTime)
    created_at     = db.Column(db.DateTime,      default=utcnow)

    def is_valid(self, order_subtotal=0):
        now = utcnow()
        if not self.is_active:
            return False, "Coupon is inactive."
        if self.expires_at and now > self.expires_at:
            return False, "Coupon has expired."
        if self.usage_limit and self.used_count >= self.usage_limit:
            return False, "Coupon usage limit reached."
        if order_subtotal < float(self.min_order):
            return False, f"Minimum order amount is ${self.min_order}."
        return True, "Valid"

    def calculate_discount(self, subtotal: float) -> float:
        if self.coupon_type == self.TYPE_PERCENTAGE:
            discount = subtotal * float(self.discount_value) / 100
            if self.max_discount:
                discount = min(discount, float(self.max_discount))
        else:
            discount = float(self.discount_value)
        return round(min(discount, subtotal), 2)

    def __repr__(self):
        return f"<Coupon {self.code}>"


# ─── Address ──────────────────────────────────────────────────────────────────

class Address(db.Model):
    __tablename__ = "addresses"

    id          = db.Column(db.Integer,     primary_key=True)
    user_id     = db.Column(db.Integer,     db.ForeignKey("users.id"), nullable=False)
    label       = db.Column(db.String(50),  default="Home")  # Home, Work, Other
    full_name   = db.Column(db.String(100), nullable=False)
    phone       = db.Column(db.String(20),  nullable=False)
    address_line1 = db.Column(db.String(200), nullable=False)
    address_line2 = db.Column(db.String(200))
    city        = db.Column(db.String(100), nullable=False)
    state       = db.Column(db.String(100), nullable=False)
    zip_code    = db.Column(db.String(20),  nullable=False)
    country     = db.Column(db.String(100), default="United States")
    is_default  = db.Column(db.Boolean,     default=False)
    created_at  = db.Column(db.DateTime,    default=utcnow)

    def __repr__(self):
        return f"<Address {self.label} - {self.city}>"


# ─── Newsletter Subscriber ────────────────────────────────────────────────────

class NewsletterSubscriber(db.Model):
    __tablename__ = "newsletter_subscribers"

    id           = db.Column(db.Integer,     primary_key=True)
    email        = db.Column(db.String(120), unique=True, nullable=False)
    is_active    = db.Column(db.Boolean,     default=True)
    subscribed_at = db.Column(db.DateTime,   default=utcnow)


# ─── Contact Message ──────────────────────────────────────────────────────────

class ContactMessage(db.Model):
    __tablename__ = "contact_messages"

    id         = db.Column(db.Integer,     primary_key=True)
    name       = db.Column(db.String(100), nullable=False)
    email      = db.Column(db.String(120), nullable=False)
    subject    = db.Column(db.String(200), nullable=False)
    message    = db.Column(db.Text,        nullable=False)
    is_read    = db.Column(db.Boolean,     default=False)
    replied_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime,    default=utcnow)
