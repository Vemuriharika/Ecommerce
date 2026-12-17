"""
Flask E-Commerce Store — Sample Data Seeder
Run:  python seed.py
"""

from app import create_app
from models import db, User, Category, Product, ProductImage, Coupon, Review

app = create_app()


def seed():
    with app.app_context():
        # ── Admin User ──────────────────────────────────────────
        if not User.query.filter_by(email="admin@watsonmart.com").first():
            admin = User(
                first_name ="Admin",
                last_name  ="User",
                username   ="admin",
                email      ="admin@watsonmart.com",
                is_admin   =True,
                is_active  =True,
                is_verified=True,
            )
            admin.set_password("Admin@123")
            db.session.add(admin)
            print("[+] Admin user created  ->  admin@watsonmart.com / Admin@123")

        # ── Demo Customer ────────────────────────────────────────
        if not User.query.filter_by(email="demo@watsonmart.com").first():
            demo = User(
                first_name ="Demo",
                last_name  ="Customer",
                username   ="democustomer",
                email      ="demo@watsonmart.com",
                is_active  =True,
                is_verified=True,
            )
            demo.set_password("Demo@1234")
            db.session.add(demo)
            print("[+] Demo user created   ->  demo@watsonmart.com / Demo@1234")

        db.session.flush()

        # ── Categories ───────────────────────────────────────────
        categories_data = [
            ("Electronics",    "bi-laptop",         "electronics",    "Gadgets, devices, and tech accessories"),
            ("Fashion",        "bi-bag",             "fashion",        "Clothing, shoes, and accessories"),
            ("Home & Living",  "bi-house-heart",     "home-living",    "Furniture, decor, and kitchen"),
            ("Sports",         "bi-bicycle",         "sports",         "Equipment, clothing, and outdoor gear"),
            ("Books",          "bi-book",            "books",          "Fiction, non-fiction, and educational"),
            ("Beauty",         "bi-stars",           "beauty",         "Skincare, makeup, and fragrances"),
            ("Toys",           "bi-joystick",        "toys",           "Games, toys, and hobbies"),
            ("Grocery",        "bi-basket",          "grocery",        "Fresh produce, pantry essentials"),
        ]

        cats = {}
        for name, icon, slug, desc in categories_data:
            existing = Category.query.filter_by(slug=slug).first()
            if not existing:
                cat = Category(name=name, slug=slug, icon=icon, description=desc, is_active=True)
                db.session.add(cat)
                db.session.flush()
                cats[slug] = cat
                print(f"  [+] Category: {name}")
            else:
                cats[slug] = existing

        # ── Products ─────────────────────────────────────────────
        import json
        products_data = [
            # Electronics
            {
                "name": "Pro Wireless Headphones X1",
                "slug": "pro-wireless-headphones-x1",
                "category": "electronics",
                "price": 129.99, "compare_price": 199.99, "stock": 45,
                "is_featured": True, "is_bestseller": True, "is_new_arrival": False,
                "image": "images/products/headphones.svg",
                "short_desc": "Premium sound quality with 40-hour battery life.",
                "description": "<p>Experience crystal-clear audio with our Pro Wireless Headphones X1. Featuring active noise cancellation and a comfortable over-ear design.</p><ul><li>40-hour battery life</li><li>Active Noise Cancellation</li><li>Bluetooth 5.0</li><li>Premium 40mm drivers</li></ul>",
                "specs": json.dumps({"Brand": "TechPro", "Battery": "40 hours", "Connectivity": "Bluetooth 5.0", "Weight": "250g", "Color": "Midnight Black"}),
            },
            {
                "name": "Ultra Slim 4K Smart TV 55\"",
                "slug": "ultra-slim-4k-smart-tv-55",
                "category": "electronics",
                "price": 699.00, "compare_price": 899.00, "stock": 12,
                "is_featured": True, "is_bestseller": False, "is_new_arrival": True,
                "image": "images/products/smart-tv.svg",
                "short_desc": "Stunning 4K HDR display with built-in streaming apps.",
                "description": "<p>Transform your living room with this breathtaking 55\" 4K Smart TV. Built-in Android TV with access to thousands of apps and games.</p>",
                "specs": json.dumps({"Display": "55\" 4K UHD", "Resolution": "3840×2160", "Smart Platform": "Android TV", "HDR": "Dolby Vision, HDR10+", "HDMI Ports": "4"}),
            },
            {
                "name": "Mechanical Gaming Keyboard RGB",
                "slug": "mechanical-gaming-keyboard-rgb",
                "category": "electronics",
                "price": 79.99, "compare_price": 119.99, "stock": 67,
                "is_featured": False, "is_bestseller": True, "is_new_arrival": False,
                "image": "images/products/keyboard.svg",
                "short_desc": "Tactile mechanical switches with per-key RGB lighting.",
                "description": "<p>Level up your gaming with our mechanical keyboard featuring Cherry MX switches and per-key RGB backlighting.</p>",
                "specs": json.dumps({"Switch Type": "Cherry MX Red", "Layout": "Full-size", "Connection": "USB-C", "RGB": "16.8M colors", "Anti-Ghosting": "Yes"}),
            },
            # Fashion
            {
                "name": "Premium Cotton Crew T-Shirt",
                "slug": "premium-cotton-crew-tshirt",
                "category": "fashion",
                "price": 24.99, "compare_price": 39.99, "stock": 200,
                "is_featured": True, "is_bestseller": True, "is_new_arrival": True,
                "image": "images/products/shirt.svg",
                "short_desc": "100% organic cotton, sustainably made.",
                "description": "<p>Our premium tee is crafted from 100% GOTS-certified organic cotton. Pre-shrunk and double-stitched for lasting comfort.</p>",
                "specs": json.dumps({"Material": "100% Organic Cotton", "Fit": "Regular", "Care": "Machine wash cold", "Sizes": "XS–3XL"}),
            },
            {
                "name": "Classic Leather Chelsea Boots",
                "slug": "classic-leather-chelsea-boots",
                "category": "fashion",
                "price": 149.99, "compare_price": 220.00, "stock": 35,
                "is_featured": True, "is_bestseller": False, "is_new_arrival": True,
                "image": "images/products/boots.svg",
                "short_desc": "Genuine leather with elastic side panels.",
                "description": "<p>Timeless Chelsea boot crafted from full-grain leather. Elastic side panels for easy on/off. Rubber lug sole for traction.</p>",
                "specs": json.dumps({"Material": "Full-grain leather", "Sole": "Rubber lug", "Closure": "Elastic side panels", "Heel": "2 inch block heel"}),
            },
            # Home & Living
            {
                "name": "Ergonomic Office Chair Pro",
                "slug": "ergonomic-office-chair-pro",
                "category": "home-living",
                "price": 349.99, "compare_price": 499.99, "stock": 20,
                "is_featured": True, "is_bestseller": True, "is_new_arrival": False,
                "image": "images/products/chair.svg",
                "short_desc": "Lumbar support, adjustable armrests, breathable mesh.",
                "description": "<p>Designed for all-day comfort, our ergonomic chair features a breathable mesh back, adjustable lumbar support, and multi-axis armrests.</p>",
                "specs": json.dumps({"Back": "Breathable mesh", "Seat Height": "17–21 inch", "Weight Capacity": "300 lbs", "Armrests": "4D adjustable", "Warranty": "5 years"}),
            },
            {
                "name": "Smart Air Purifier 300 sq ft",
                "slug": "smart-air-purifier-300sqft",
                "category": "home-living",
                "price": 189.99, "compare_price": 249.99, "stock": 30,
                "is_featured": False, "is_bestseller": True, "is_new_arrival": True,
                "image": "images/products/air-purifier.svg",
                "short_desc": "HEPA filtration with real-time air quality display.",
                "description": "<p>Breathe cleaner air with our smart purifier. True HEPA H13 filter captures 99.97% of particles. App-controlled and whisper-quiet.</p>",
                "specs": json.dumps({"Coverage": "300 sq ft", "Filter": "True HEPA H13", "Noise": "22dB quiet mode", "Smart": "Wi-Fi + App", "CADR": "200 m³/h"}),
            },
            # Sports
            {
                "name": "Pro Running Shoes Ultralight",
                "slug": "pro-running-shoes-ultralight",
                "category": "sports",
                "price": 119.99, "compare_price": 169.99, "stock": 80,
                "is_featured": True, "is_bestseller": True, "is_new_arrival": False,
                "image": "images/products/running-shoes.svg",
                "short_desc": "Carbon fibre plate for elite energy return.",
                "description": "<p>Designed for serious runners. Our carbon plate technology delivers exceptional energy return and propulsion for your best race day performance.</p>",
                "specs": json.dumps({"Weight": "225g (UK9)", "Drop": "8mm", "Upper": "Engineered mesh", "Sole": "Carbon fibre plate", "Midsole": "Responsive foam"}),
            },
            # Books
            {
                "name": "Clean Code: A Handbook",
                "slug": "clean-code-handbook",
                "category": "books",
                "price": 34.99, "compare_price": None, "stock": 150,
                "is_featured": False, "is_bestseller": True, "is_new_arrival": False,
                "image": "images/products/book.svg",
                "short_desc": "Essential reading for every developer.",
                "description": "<p>Robert C. Martin's legendary guide to writing clean, maintainable code. A must-read for professional software developers at any level.</p>",
                "specs": json.dumps({"Author": "Robert C. Martin", "Pages": "464", "Publisher": "Prentice Hall", "ISBN": "978-0132350884", "Format": "Paperback"}),
            },
            # Beauty
            {
                "name": "Vitamin C Brightening Serum",
                "slug": "vitamin-c-brightening-serum",
                "category": "beauty",
                "price": 42.00, "compare_price": 65.00, "stock": 95,
                "is_featured": True, "is_bestseller": True, "is_new_arrival": True,
                "image": "images/products/serum.svg",
                "short_desc": "20% Vitamin C + Hyaluronic Acid for radiant skin.",
                "description": "<p>Our powerful antioxidant serum combines 20% Vitamin C, hyaluronic acid, and niacinamide to brighten, hydrate, and even skin tone.</p>",
                "specs": json.dumps({"Key Ingredient": "20% L-Ascorbic Acid", "Skin Type": "All skin types", "Size": "30ml", "Free From": "Parabens, SLS", "SPF": "Not included"}),
            },
            # Toys
            {
                "name": "STEM Robot Builder Kit",
                "slug": "stem-robot-builder-kit",
                "category": "toys",
                "price": 59.99, "compare_price": 79.99, "stock": 55,
                "is_featured": True, "is_bestseller": False, "is_new_arrival": True,
                "image": "images/products/robot-kit.svg",
                "short_desc": "Educational robotics kit for ages 8+.",
                "description": "<p>Inspire young minds with this hands-on robotics kit. Build and program your own robot with step-by-step instructions and an intuitive coding app.</p>",
                "specs": json.dumps({"Age Range": "8–14", "Pieces": "200+", "Battery": "4×AA (not included)", "App": "iOS & Android", "Difficulty": "Beginner–Intermediate"}),
            },
            # Grocery
            {
                "name": "Organic Green Tea (100 bags)",
                "slug": "organic-green-tea-100-bags",
                "category": "grocery",
                "price": 14.99, "compare_price": 19.99, "stock": 300,
                "is_featured": False, "is_bestseller": True, "is_new_arrival": False,
                "image": "images/products/green-tea.svg",
                "short_desc": "USDA certified organic, single-origin leaves.",
                "description": "<p>Premium USDA-certified organic green tea from the Darjeeling highlands. Individually wrapped for freshness. Rich in antioxidants.</p>",
                "specs": json.dumps({"Origin": "Darjeeling, India", "Certification": "USDA Organic", "Count": "100 bags", "Caffeine": "Low", "Packaging": "Eco-friendly box"}),
            },
        ]

        for pdata in products_data:
            existing_product = Product.query.filter_by(slug=pdata["slug"]).first()
            if not existing_product:
                cat = cats.get(pdata["category"])
                if not cat:
                    continue
                p = Product(
                    name          =pdata["name"],
                    slug          =pdata["slug"],
                    category_id   =cat.id,
                    price         =pdata["price"],
                    compare_price =pdata.get("compare_price"),
                    stock         =pdata["stock"],
                    description   =pdata["description"],
                    short_desc    =pdata["short_desc"],
                    specifications=pdata.get("specs"),
                    is_active     =True,
                    is_featured   =pdata["is_featured"],
                    is_bestseller =pdata["is_bestseller"],
                    is_new_arrival=pdata["is_new_arrival"],
                    avg_rating    =round(__import__("random").uniform(3.8, 5.0), 1),
                    review_count  =__import__("random").randint(5, 120),
                    view_count    =__import__("random").randint(50, 2000),
                    sale_count    =__import__("random").randint(10, 500),
                    sku           =f"SKU-{pdata['slug'][:8].upper()}",
                )
                db.session.add(p)
                db.session.flush()

                img = ProductImage(
                    product_id=p.id,
                    image_url =pdata["image"],
                    alt_text  =p.name,
                    is_primary=True,
                    sort_order=0,
                )
                db.session.add(img)
                print(f"  [+] Product: {pdata['name']}")
            else:
                # Update existing product's primary image if it's still the old placeholder
                primary_img = existing_product.images.filter_by(is_primary=True).first()
                if primary_img and primary_img.image_url in ("images/default_product.jpg", "images/products/default-product.svg"):
                    primary_img.image_url = pdata["image"]
                    primary_img.alt_text  = existing_product.name
                    print(f"  [~] Updated image for: {pdata['name']}")

        # ── Coupons ───────────────────────────────────────────────
        coupons_data = [
            ("WELCOME10", "percentage", 10, 0,    None, "10% off for new users"),
            ("SAVE20",    "percentage", 20, 50,   None, "20% off orders over $50"),
            ("FLAT15",    "fixed",      15, 30,   None, "Flat $15 off orders over $30"),
            ("FREESHIP",  "percentage", 100, 0,    10,  "Free shipping coupon"),
        ]
        for code, ctype, val, min_ord, max_disc, desc in coupons_data:
            if not Coupon.query.filter_by(code=code).first():
                c = Coupon(
                    code          =code,
                    coupon_type   =ctype,
                    discount_value=val,
                    min_order     =min_ord,
                    max_discount  =max_disc,
                    description   =desc,
                    is_active     =True,
                    usage_limit   =500,
                )
                db.session.add(c)
                print(f"  [+] Coupon: {code}")

        db.session.commit()
        print("\n[SUCCESS] Database seeded successfully!")
        print("   Admin:   admin@watsonmart.com / Admin@123")
        print("   Demo:    demo@watsonmart.com  / Demo@1234")
        print("   Coupons: WELCOME10 · SAVE20 · FLAT15 · FREESHIP")


if __name__ == "__main__":
    seed()
