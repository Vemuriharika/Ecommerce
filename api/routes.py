"""
WatsonMart REST API — Route index
This module is imported by Flask when the /api blueprint is registered.
It exists primarily for IDE navigation; actual routes live in the
sub-modules (auth.py, products.py, cart.py, orders.py).
"""

from .auth     import auth_api_bp       # noqa: F401
from .products import products_api_bp   # noqa: F401
from .cart     import cart_api_bp       # noqa: F401
from .orders   import orders_api_bp     # noqa: F401

__all__ = [
    "auth_api_bp",
    "products_api_bp",
    "cart_api_bp",
    "orders_api_bp",
]
