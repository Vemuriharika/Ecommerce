"""
WatsonMart REST API — Product endpoints
GET /api/products
GET /api/products/search?q=
GET /api/products/category/<category_slug>
GET /api/products/<product_id>

All endpoints are public (no JWT required).
All error responses return JSON; no HTML is ever produced.
"""

from flask import request, Blueprint
from models import Product, Category, db
from .utils import success_response, error_response, serialize_product, logger

products_api_bp = Blueprint("api_products", __name__)

# Valid sort values accepted by query params
_VALID_SORT = {"newest", "price_asc", "price_desc", "rating"}

_SORT_MAP = {
    "price_asc":  lambda: Product.price.asc(),
    "price_desc": lambda: Product.price.desc(),
    "rating":     lambda: Product.avg_rating.desc(),
    "newest":     lambda: Product.created_at.desc(),
}


# ─── GET /api/products ───────────────────────────────────────────────────────

@products_api_bp.route("/products", methods=["GET"])
def list_products():
    """
    Return a paginated list of active products.

    Query params:
        page     (int,  default 1)
        per_page (int,  default 20, max 100)
        featured (bool) – filter to featured products only
        sort     (str)  – newest | price_asc | price_desc | rating (default: newest)

    Returns:
        200 + products + pagination
    """
    page     = max(1, request.args.get("page", 1, type=int))
    per_page = min(100, max(1, request.args.get("per_page", 20, type=int)))
    featured = request.args.get("featured", "").lower() == "true"
    sort     = request.args.get("sort", "newest")

    if sort not in _VALID_SORT:
        return error_response(
            f"Invalid sort value '{sort}'. Valid values: {', '.join(sorted(_VALID_SORT))}.",
            400,
        )

    query = Product.query.filter_by(is_active=True)

    if featured:
        query = query.filter_by(is_featured=True)

    query = query.order_by(_SORT_MAP.get(sort, _SORT_MAP["newest"])())

    pagination = query.paginate(page=page, per_page=per_page, error_out=False)

    logger.info("LIST_PRODUCTS page=%s per_page=%s total=%s", page, per_page, pagination.total)

    return success_response(
        data={
            "products": [serialize_product(p) for p in pagination.items],
            "pagination": {
                "page":     pagination.page,
                "per_page": pagination.per_page,
                "total":    pagination.total,
                "pages":    pagination.pages,
                "has_next": pagination.has_next,
                "has_prev": pagination.has_prev,
            },
        },
        message="Products retrieved successfully.",
    )


# ─── GET /api/products/search?q= ─────────────────────────────────────────────

@products_api_bp.route("/products/search", methods=["GET"])
def search_products():
    """
    Search products by name, description, short_desc, or category name.

    Query params:
        q        (str, required) – search term
        page     (int, default 1)
        per_page (int, default 20, max 100)

    Returns:
        200 + query + products + pagination
        400 – if q is missing
    """
    q = (request.args.get("q") or "").strip()
    if not q:
        return error_response("Query parameter 'q' is required.", 400, errors=["'q' must be a non-empty string."])

    page     = max(1, request.args.get("page", 1, type=int))
    per_page = min(100, max(1, request.args.get("per_page", 20, type=int)))
    like     = f"%{q}%"

    query = (
        Product.query
        .join(Category, Product.category_id == Category.id)
        .filter(Product.is_active == True)  # noqa: E712
        .filter(
            db.or_(
                Product.name.ilike(like),
                Product.description.ilike(like),
                Product.short_desc.ilike(like),
                Category.name.ilike(like),
            )
        )
        .order_by(Product.avg_rating.desc())
    )

    pagination = query.paginate(page=page, per_page=per_page, error_out=False)

    logger.info("SEARCH_PRODUCTS q=%r total=%s", q, pagination.total)

    return success_response(
        data={
            "query": q,
            "products": [serialize_product(p) for p in pagination.items],
            "pagination": {
                "page":     pagination.page,
                "per_page": pagination.per_page,
                "total":    pagination.total,
                "pages":    pagination.pages,
                "has_next": pagination.has_next,
                "has_prev": pagination.has_prev,
            },
        },
        message=f"Found {pagination.total} result(s) for '{q}'.",
    )


# ─── GET /api/products/category/<category_slug> ──────────────────────────────

@products_api_bp.route("/products/category/<string:category_slug>", methods=["GET"])
def products_by_category(category_slug):
    """
    Return active products belonging to the given category slug.

    Path params:
        category_slug – URL slug of the category (e.g. "electronics")

    Query params:
        page     (int, default 1)
        per_page (int, default 20, max 100)
        sort     (str) – newest | price_asc | price_desc | rating

    Returns:
        200 + category + products + pagination
        404 – category not found
    """
    category = Category.query.filter_by(slug=category_slug, is_active=True).first()
    if category is None:
        return error_response(f"Category '{category_slug}' not found.", 404)

    page     = max(1, request.args.get("page", 1, type=int))
    per_page = min(100, max(1, request.args.get("per_page", 20, type=int)))
    sort     = request.args.get("sort", "newest")

    if sort not in _VALID_SORT:
        return error_response(
            f"Invalid sort value '{sort}'. Valid values: {', '.join(sorted(_VALID_SORT))}.",
            400,
        )

    query = (
        Product.query
        .filter_by(is_active=True, category_id=category.id)
        .order_by(_SORT_MAP.get(sort, _SORT_MAP["newest"])())
    )
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)

    logger.info("PRODUCTS_BY_CATEGORY slug=%s total=%s", category_slug, pagination.total)

    return success_response(
        data={
            "category": {"id": category.id, "name": category.name, "slug": category.slug},
            "products": [serialize_product(p) for p in pagination.items],
            "pagination": {
                "page":     pagination.page,
                "per_page": pagination.per_page,
                "total":    pagination.total,
                "pages":    pagination.pages,
                "has_next": pagination.has_next,
                "has_prev": pagination.has_prev,
            },
        },
        message=f"Products in '{category.name}' retrieved successfully.",
    )


# ─── GET /api/products/<product_id> ──────────────────────────────────────────

@products_api_bp.route("/products/<int:product_id>", methods=["GET"])
def get_product(product_id):
    """
    Return a single active product by its integer ID.

    Path params:
        product_id (int) – the product's primary key

    Returns:
        200 + product
        404 – product not found
    """
    product = Product.query.filter_by(id=product_id, is_active=True).first()
    if product is None:
        return error_response(f"Product with id {product_id} not found.", 404)

    # Increment view count (best-effort; ignore DB errors)
    try:
        product.view_count = (product.view_count or 0) + 1
        db.session.commit()
    except Exception:
        db.session.rollback()

    logger.info("GET_PRODUCT product_id=%s", product_id)

    return success_response(
        data=serialize_product(product),
        message="Product retrieved successfully.",
    )
