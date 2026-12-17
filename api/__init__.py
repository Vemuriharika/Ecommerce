"""
WatsonMart REST API — Blueprint package
Registers all sub-blueprints under the /api prefix.

Features wired here:
  • GET  /api/health       — liveness / readiness probe
  • Global JSON error handlers for 400, 401, 403, 404, 405, 422, 500
  • Per-request logging via after_request
  • CSRF exemption for all /api/* routes
"""

import logging
import logging.config

from flask import Blueprint, jsonify, request

from .utils import log_request, error_response

# ─── Top-level API blueprint ─────────────────────────────────────────────────
api_bp = Blueprint("api", __name__, url_prefix="/api")


# ─── Logging setup ───────────────────────────────────────────────────────────

def _configure_logging():
    """Configure structured logging for the watsonmart.api namespace."""
    logging.config.dictConfig({
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {
            "json_like": {
                "format": "[%(asctime)s] %(levelname)s %(name)s — %(message)s",
                "datefmt": "%Y-%m-%dT%H:%M:%S",
            }
        },
        "handlers": {
            "console": {
                "class":     "logging.StreamHandler",
                "formatter": "json_like",
                "level":     "DEBUG",
            }
        },
        "loggers": {
            "watsonmart.api": {
                "handlers": ["console"],
                "level":    "INFO",
                "propagate": False,
            }
        },
    })


_configure_logging()
logger = logging.getLogger("watsonmart.api")


# ─── Request / response logging ───────────────────────────────────────────────

@api_bp.after_request
def _log_request(response):
    """Log every request that hits any /api/* endpoint."""
    return log_request(response)


# ─── Health check ─────────────────────────────────────────────────────────────

@api_bp.route("/health", methods=["GET"])
def health():
    """
    GET /api/health

    Liveness / readiness probe for load balancers, k8s, and IBM watsonx.
    Verifies the database connection and returns version information.

    Returns 200 when healthy, 503 when the database is unreachable.
    """
    from models import db

    db_status = "connected"
    try:
        db.session.execute(db.text("SELECT 1"))
    except Exception as exc:
        logger.error("HEALTH_DB_FAIL err=%s", str(exc))
        db_status = "unavailable"

    healthy = db_status == "connected"
    payload = {
        "success":  healthy,
        "status":   "healthy" if healthy else "unhealthy",
        "database": db_status,
        "version":  "1.0.0",
    }
    response = jsonify(payload)
    response.status_code = 200 if healthy else 503
    return response


# ─── Global JSON error handlers ───────────────────────────────────────────────
# These handlers are registered on the *blueprint* so they only fire for
# /api/* requests, leaving the HTML error handlers in routes.py untouched
# for the web front-end.

@api_bp.app_errorhandler(400)
def handle_400(e):
    if request.path.startswith("/api/"):
        logger.warning("HTTP_400 path=%s", request.path)
        return error_response(
            getattr(e, "description", "Bad request."),
            400,
        )
    # Fall through to the HTML handler registered in routes.py
    raise e


@api_bp.app_errorhandler(401)
def handle_401(e):
    if request.path.startswith("/api/"):
        logger.warning("HTTP_401 path=%s", request.path)
        return error_response("Unauthorized. Please provide a valid Bearer token.", 401)
    raise e


@api_bp.app_errorhandler(403)
def handle_403(e):
    if request.path.startswith("/api/"):
        logger.warning("HTTP_403 path=%s", request.path)
        return error_response("Forbidden. You do not have permission to access this resource.", 403)
    raise e


@api_bp.app_errorhandler(404)
def handle_404(e):
    if request.path.startswith("/api/"):
        logger.warning("HTTP_404 path=%s", request.path)
        return error_response(f"The requested API endpoint '{request.path}' was not found.", 404)
    raise e


@api_bp.app_errorhandler(405)
def handle_405(e):
    if request.path.startswith("/api/"):
        logger.warning("HTTP_405 path=%s method=%s", request.path, request.method)
        allowed = getattr(e, "valid_methods", None) or []
        return error_response(
            f"Method '{request.method}' is not allowed on '{request.path}'. "
            f"Allowed: {', '.join(sorted(allowed)) if allowed else 'see docs'}.",
            405,
        )
    raise e


@api_bp.app_errorhandler(422)
def handle_422(e):
    if request.path.startswith("/api/"):
        logger.warning("HTTP_422 path=%s", request.path)
        return error_response(
            getattr(e, "description", "Unprocessable entity."),
            422,
        )
    raise e


@api_bp.app_errorhandler(500)
def handle_500(e):
    if request.path.startswith("/api/"):
        logger.exception("HTTP_500 path=%s", request.path)
        return error_response("Internal server error. Please try again later.", 500)
    raise e


# ─── Package initialiser ──────────────────────────────────────────────────────

def init_api(app):
    """Register the API blueprint (and all nested routes) with the Flask app."""
    from .auth     import auth_api_bp
    from .products import products_api_bp
    from .cart     import cart_api_bp
    from .orders   import orders_api_bp

    api_bp.register_blueprint(auth_api_bp)
    api_bp.register_blueprint(products_api_bp)
    api_bp.register_blueprint(cart_api_bp)
    api_bp.register_blueprint(orders_api_bp)

    app.register_blueprint(api_bp)

    # ── Exempt ALL /api/* routes from CSRF protection ─────────────────────
    # watsonx Orchestrate (and any machine client) sends Bearer tokens, not
    # CSRF cookies, so CSRF checks must be disabled for the entire API prefix.
    try:
        from flask_wtf.csrf import CSRFProtect
        csrf: CSRFProtect = app.extensions.get("csrf")
        if csrf is not None:
            csrf.exempt(api_bp)
            logger.info("CSRF exemption applied to /api/* blueprint")
    except Exception as exc:
        logger.warning("CSRF exemption skipped: %s", exc)

    logger.info(
        "WatsonMart API initialised — endpoints: "
        "/api/health, /api/login, /api/logout, /api/profile, "
        "/api/products, /api/products/search, "
        "/api/products/category/<slug>, /api/products/<id>, "
        "/api/cart, /api/cart/add, /api/cart/update, "
        "/api/cart/remove/<id>, /api/cart/clear, "
        "/api/orders, /api/orders/<id>"
    )
