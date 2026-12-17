"""
Flask E-Commerce Store - Configuration
Supports multiple environments: development, testing, production
"""

import os
from datetime import timedelta


class Config:
    """Base configuration with shared settings."""

    # ── Security ──────────────────────────────────────────────────────────────
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-production-!@#$%")
    WTF_CSRF_ENABLED = True
    WTF_CSRF_TIME_LIMIT = 3600  # 1 hour

    # ── Database ──────────────────────────────────────────────────────────────
    # Default: SQLite (easy local dev); switch to MySQL via DATABASE_URL env var
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL",
        "sqlite:///ecommerce.db"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_recycle": 300,
        "pool_pre_ping": True,
    }

    # ── Session ───────────────────────────────────────────────────────────────
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)
    REMEMBER_COOKIE_DURATION = timedelta(days=30)
    REMEMBER_COOKIE_HTTPONLY = True

    # ── File Uploads ──────────────────────────────────────────────────────────
    UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), "static", "uploads")
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB
    ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}

    # ── Pagination ────────────────────────────────────────────────────────────
    PRODUCTS_PER_PAGE = 12
    ORDERS_PER_PAGE = 10
    REVIEWS_PER_PAGE = 5

    # ── Mail (configure for password reset) ──────────────────────────────────
    MAIL_SERVER = os.environ.get("MAIL_SERVER", "smtp.gmail.com")
    MAIL_PORT = int(os.environ.get("MAIL_PORT", 587))
    MAIL_USE_TLS = True
    MAIL_USERNAME = os.environ.get("MAIL_USERNAME", "")
    MAIL_PASSWORD = os.environ.get("MAIL_PASSWORD", "")
    MAIL_DEFAULT_SENDER = os.environ.get("MAIL_DEFAULT_SENDER", "noreply@watsonmart.com")

    # ── Stripe Payment ────────────────────────────────────────────────────────
    STRIPE_PUBLIC_KEY = os.environ.get("STRIPE_PUBLIC_KEY", "pk_test_placeholder")
    STRIPE_SECRET_KEY = os.environ.get("STRIPE_SECRET_KEY", "sk_test_placeholder")

    # ── PayPal Payment ────────────────────────────────────────────────────────
    PAYPAL_CLIENT_ID = os.environ.get("PAYPAL_CLIENT_ID", "paypal_client_id_placeholder")
    PAYPAL_SECRET = os.environ.get("PAYPAL_SECRET", "paypal_secret_placeholder")
    PAYPAL_MODE = "sandbox"  # "live" for production

    # ── Razorpay Payment ──────────────────────────────────────────────────────
    RAZORPAY_KEY_ID = os.environ.get("RAZORPAY_KEY_ID", "rzp_test_placeholder")
    RAZORPAY_KEY_SECRET = os.environ.get("RAZORPAY_KEY_SECRET", "rzp_secret_placeholder")

    # ── Store Settings ────────────────────────────────────────────────────────
    STORE_NAME = "WatsonMart"
    STORE_CURRENCY = "USD"
    STORE_CURRENCY_SYMBOL = "$"
    TAX_RATE = 0.08          # 8%
    FREE_SHIPPING_THRESHOLD = 50.00
    STANDARD_SHIPPING = 5.99
    EXPRESS_SHIPPING = 15.99

    # ── IBM watsonx Orchestrate (AI Chat Widget) ──────────────────────────────
    WATSONX_API_KEY    = os.environ.get("WATSONX_API_KEY", "")
    WATSONX_API_URL    = os.environ.get("WATSONX_API_URL", "").rstrip("/")
    WATSONX_AGENT_ID   = os.environ.get("WATSONX_AGENT_ID", "")
    WATSONX_AGENT_NAME = os.environ.get("WATSONX_AGENT_NAME", "Leo_Agent")
    WATSONX_PROJECT_ID = os.environ.get("WATSONX_PROJECT_ID", "")

    # ── Admin ─────────────────────────────────────────────────────────────────
    ADMIN_EMAIL = os.environ.get("ADMIN_EMAIL", "admin@watsonmart.com")
    ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "Admin@123")


class DevelopmentConfig(Config):
    """Development-specific settings."""
    DEBUG = True
    TESTING = False
    SESSION_COOKIE_SECURE = False
    # TEMPORARY - for API testing
    WTF_CSRF_ENABLED = False


class TestingConfig(Config):
    """Testing-specific settings."""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    WTF_CSRF_ENABLED = False


class ProductionConfig(Config):
    """Production-specific settings — tighten security."""
    DEBUG = False
    TESTING = False
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_SAMESITE = "Strict"

    @classmethod
    def init_app(cls, app):
        Config.init_app(app)
        # Log errors to stderr in production
        import logging
        from logging import StreamHandler
        file_handler = StreamHandler()
        file_handler.setLevel(logging.WARNING)
        app.logger.addHandler(file_handler)


# Config selector
config = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
    "default": DevelopmentConfig,
}
