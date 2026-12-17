"""
Update existing product image records to use the new SVG images.
Run: python update_product_images.py
"""

from app import create_app
from models import db, Product, ProductImage

app = create_app()

# Map product slug → image path
IMAGE_MAP = {
    "pro-wireless-headphones-x1":    "images/products/headphones.svg",
    "ultra-slim-4k-smart-tv-55":     "images/products/smart-tv.svg",
    "mechanical-gaming-keyboard-rgb": "images/products/keyboard.svg",
    "premium-cotton-crew-tshirt":    "images/products/shirt.svg",
    "classic-leather-chelsea-boots": "images/products/boots.svg",
    "ergonomic-office-chair-pro":    "images/products/chair.svg",
    "smart-air-purifier-300sqft":    "images/products/air-purifier.svg",
    "pro-running-shoes-ultralight":  "images/products/running-shoes.svg",
    "clean-code-handbook":           "images/products/book.svg",
    "vitamin-c-brightening-serum":   "images/products/serum.svg",
    "stem-robot-builder-kit":        "images/products/robot-kit.svg",
    "organic-green-tea-100-bags":    "images/products/green-tea.svg",
}

with app.app_context():
    updated = 0
    for slug, image_path in IMAGE_MAP.items():
        product = Product.query.filter_by(slug=slug).first()
        if not product:
            print(f"  [!] Product not found: {slug}")
            continue

        # Remove all existing images for this product and replace with correct one
        existing = product.images.filter_by(is_primary=True).first()
        if existing:
            existing.image_url = image_path
            existing.alt_text  = product.name
            print(f"  [~] Updated: {product.name}")
        else:
            new_img = ProductImage(
                product_id=product.id,
                image_url =image_path,
                alt_text  =product.name,
                is_primary=True,
                sort_order=0,
            )
            db.session.add(new_img)
            print(f"  [+] Added image: {product.name}")
        updated += 1

    db.session.commit()
    print(f"\n[SUCCESS] Updated {updated} product images.")
