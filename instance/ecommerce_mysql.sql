-- MySQL migration script generated from SQLite

-- database creation
-- Create Database ecommerce;

use ecommerce;

-- Table: users
CREATE TABLE users (
	id INTEGER NOT NULL, 
	username VARCHAR(80) NOT NULL, 
	email VARCHAR(120) NOT NULL, 
	password_hash VARCHAR(256) NOT NULL, 
	first_name VARCHAR(50) NOT NULL, 
	last_name VARCHAR(50) NOT NULL, 
	phone VARCHAR(20), 
	avatar VARCHAR(200), 
	is_admin TINYINT(1), 
	is_active TINYINT(1), 
	is_verified TINYINT(1), 
	verify_token VARCHAR(100), 
	reset_token VARCHAR(100), 
	reset_expires DATETIME, 
	created_at DATETIME, 
	updated_at DATETIME, 
	last_login DATETIME, 
	PRIMARY KEY (id), 
	UNIQUE (username), 
	UNIQUE (email)
);
INSERT INTO users (id, username, email, password_hash, first_name, last_name, phone, avatar, is_admin, is_active, is_verified, verify_token, reset_token, reset_expires, created_at, updated_at, last_login) VALUES (1, 'admin', 'admin@flaskstore.com', '$2b$12$NniTl5UKtvN5FCk6eZ3SHeIsSQdBK2nRg4r2UkF4uu3lk4gmHkw8K', 'Admin', 'User', NULL, 'default_avatar.png', 1, 1, 1, NULL, NULL, NULL, '2026-07-05 08:17:14.432501', '2026-07-05 08:17:14.432506', NULL);
INSERT INTO users (id, username, email, password_hash, first_name, last_name, phone, avatar, is_admin, is_active, is_verified, verify_token, reset_token, reset_expires, created_at, updated_at, last_login) VALUES (2, 'democustomer', 'demo@flaskstore.com', '$2b$12$nRCKRaABpRmEM1mrcubwT.lY4NoXBjpunEwYRAofYrR.g/GJKTANW', 'Demo', 'Customer', NULL, 'default_avatar.png', 0, 1, 1, NULL, NULL, NULL, '2026-07-05 08:17:14.762227', '2026-07-05 08:17:14.762232', NULL);
INSERT INTO users (id, username, email, password_hash, first_name, last_name, phone, avatar, is_admin, is_active, is_verified, verify_token, reset_token, reset_expires, created_at, updated_at, last_login) VALUES (3, 'John_Doe', 'johndoe12@gmail.com', '$2b$12$2LkWbA8nhPmAwtMCbpnZbucEVtMSFsnC3nnL29wZ/OWbb3apcxW8m', 'John', 'Doe', NULL, 'default_avatar.png', 0, 1, 1, 'xP5hofKbqOaAhYz5J-7XUcUVHwwbHDGJNlY5FklRoDY', NULL, NULL, '2026-07-05 09:12:50.766816', '2026-07-07 06:54:36.826748', '2026-07-07 06:54:36.821389');

-- Table: categories
CREATE TABLE categories (
	id INTEGER NOT NULL, 
	name VARCHAR(100) NOT NULL, 
	slug VARCHAR(120) NOT NULL, 
	description TEXT, 
	image VARCHAR(200), 
	icon VARCHAR(60), 
	is_active TINYINT(1), 
	sort_order INTEGER, 
	created_at DATETIME, 
	PRIMARY KEY (id), 
	UNIQUE (name), 
	UNIQUE (slug)
);
INSERT INTO categories (id, name, slug, description, image, icon, is_active, sort_order, created_at) VALUES (1, 'Electronics', 'electronics', 'Gadgets, devices, and tech accessories', 'category_default.jpg', 'bi-laptop', 1, 0, '2026-07-05 08:17:14.765155');
INSERT INTO categories (id, name, slug, description, image, icon, is_active, sort_order, created_at) VALUES (2, 'Fashion', 'fashion', 'Clothing, shoes, and accessories', 'category_default.jpg', 'bi-bag', 1, 0, '2026-07-05 08:17:14.766507');
INSERT INTO categories (id, name, slug, description, image, icon, is_active, sort_order, created_at) VALUES (3, 'Home & Living', 'home-living', 'Furniture, decor, and kitchen', 'category_default.jpg', 'bi-house-heart', 1, 0, '2026-07-05 08:17:14.767270');
INSERT INTO categories (id, name, slug, description, image, icon, is_active, sort_order, created_at) VALUES (4, 'Sports', 'sports', 'Equipment, clothing, and outdoor gear', 'category_default.jpg', 'bi-bicycle', 1, 0, '2026-07-05 08:17:14.768066');
INSERT INTO categories (id, name, slug, description, image, icon, is_active, sort_order, created_at) VALUES (5, 'Books', 'books', 'Fiction, non-fiction, and educational', 'category_default.jpg', 'bi-book', 1, 0, '2026-07-05 08:17:14.768911');
INSERT INTO categories (id, name, slug, description, image, icon, is_active, sort_order, created_at) VALUES (6, 'Beauty', 'beauty', 'Skincare, makeup, and fragrances', 'category_default.jpg', 'bi-stars', 1, 0, '2026-07-05 08:17:14.769818');
INSERT INTO categories (id, name, slug, description, image, icon, is_active, sort_order, created_at) VALUES (7, 'Toys', 'toys', 'Games, toys, and hobbies', 'category_default.jpg', 'bi-joystick', 1, 0, '2026-07-05 08:17:14.770706');
INSERT INTO categories (id, name, slug, description, image, icon, is_active, sort_order, created_at) VALUES (8, 'Grocery', 'grocery', 'Fresh produce, pantry essentials', 'category_default.jpg', 'bi-basket', 1, 0, '2026-07-05 08:17:14.771583');

-- Table: tags
CREATE TABLE tags (
	id INTEGER NOT NULL, 
	name VARCHAR(50) NOT NULL, 
	slug VARCHAR(60) NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (name), 
	UNIQUE (slug)
);

-- Table: coupons
CREATE TABLE coupons (
	id INTEGER NOT NULL, 
	code VARCHAR(50) NOT NULL, 
	description VARCHAR(200), 
	coupon_type VARCHAR(20), 
	discount_value NUMERIC(10, 2) NOT NULL, 
	min_order NUMERIC(10, 2), 
	max_discount NUMERIC(10, 2), 
	usage_limit INTEGER, 
	used_count INTEGER, 
	is_active TINYINT(1), 
	expires_at DATETIME, 
	created_at DATETIME, 
	PRIMARY KEY (id), 
	UNIQUE (code)
);
INSERT INTO coupons (id, code, description, coupon_type, discount_value, min_order, max_discount, usage_limit, used_count, is_active, expires_at, created_at) VALUES (1, 'WELCOME10', '10% off for new users', 'percentage', 10, 0, NULL, 500, 0, 1, NULL, '2026-07-05 08:17:14.810774');
INSERT INTO coupons (id, code, description, coupon_type, discount_value, min_order, max_discount, usage_limit, used_count, is_active, expires_at, created_at) VALUES (2, 'SAVE20', '20% off orders over $50', 'percentage', 20, 50, NULL, 500, 0, 1, NULL, '2026-07-05 08:17:14.811944');
INSERT INTO coupons (id, code, description, coupon_type, discount_value, min_order, max_discount, usage_limit, used_count, is_active, expires_at, created_at) VALUES (3, 'FLAT15', 'Flat $15 off orders over $30', 'fixed', 15, 30, NULL, 500, 0, 1, NULL, '2026-07-05 08:17:14.812691');
INSERT INTO coupons (id, code, description, coupon_type, discount_value, min_order, max_discount, usage_limit, used_count, is_active, expires_at, created_at) VALUES (4, 'FREESHIP', 'Free shipping coupon', 'percentage', 100, 0, 10, 500, 0, 1, NULL, '2026-07-05 08:17:14.813271');

-- Table: newsletter_subscribers
CREATE TABLE newsletter_subscribers (
	id INTEGER NOT NULL, 
	email VARCHAR(120) NOT NULL, 
	is_active TINYINT(1), 
	subscribed_at DATETIME, 
	PRIMARY KEY (id), 
	UNIQUE (email)
);

-- Table: contact_messages
CREATE TABLE contact_messages (
	id INTEGER NOT NULL, 
	name VARCHAR(100) NOT NULL, 
	email VARCHAR(120) NOT NULL, 
	subject VARCHAR(200) NOT NULL, 
	message TEXT NOT NULL, 
	is_read TINYINT(1), 
	replied_at DATETIME, 
	created_at DATETIME, 
	PRIMARY KEY (id)
);

-- Table: products
CREATE TABLE products (
	id INTEGER NOT NULL, 
	name VARCHAR(200) NOT NULL, 
	slug VARCHAR(220) NOT NULL, 
	description TEXT NOT NULL, 
	short_desc VARCHAR(500), 
	specifications TEXT, 
	category_id INTEGER NOT NULL, 
	price NUMERIC(10, 2) NOT NULL, 
	compare_price NUMERIC(10, 2), 
	cost_price NUMERIC(10, 2), 
	sku VARCHAR(100), 
	stock INTEGER, 
	low_stock_threshold INTEGER, 
	weight FLOAT, 
	is_active TINYINT(1), 
	is_featured TINYINT(1), 
	is_bestseller TINYINT(1), 
	is_new_arrival TINYINT(1), 
	avg_rating FLOAT, 
	review_count INTEGER, 
	view_count INTEGER, 
	sale_count INTEGER, 
	created_at DATETIME, 
	updated_at DATETIME, 
	PRIMARY KEY (id), 
	UNIQUE (slug), 
	FOREIGN KEY(category_id) REFERENCES categories (id), 
	UNIQUE (sku)
);
INSERT INTO products (id, name, slug, description, short_desc, specifications, category_id, price, compare_price, cost_price, sku, stock, low_stock_threshold, weight, is_active, is_featured, is_bestseller, is_new_arrival, avg_rating, review_count, view_count, sale_count, created_at, updated_at) VALUES (1, 'Pro Wireless Headphones X1', 'pro-wireless-headphones-x1', '<p>Experience crystal-clear audio with our Pro Wireless Headphones X1. Featuring active noise cancellation and a comfortable over-ear design.</p><ul><li>40-hour battery life</li><li>Active Noise Cancellation</li><li>Bluetooth 5.0</li><li>Premium 40mm drivers</li></ul>', 'Premium sound quality with 40-hour battery life.', '{"Brand": "TechPro", "Battery": "40 hours", "Connectivity": "Bluetooth 5.0", "Weight": "250g", "Color": "Midnight Black"}', 1, 129.99, 199.99, NULL, 'SKU-PRO-WIRE', 45, 5, 0.0, 1, 1, 1, 0, 4.0, 56, 891, 242, '2026-07-05 08:17:14.780237', '2026-07-05 08:27:31.497301');
INSERT INTO products (id, name, slug, description, short_desc, specifications, category_id, price, compare_price, cost_price, sku, stock, low_stock_threshold, weight, is_active, is_featured, is_bestseller, is_new_arrival, avg_rating, review_count, view_count, sale_count, created_at, updated_at) VALUES (2, 'Ultra Slim 4K Smart TV 55"', 'ultra-slim-4k-smart-tv-55', '<p>Transform your living room with this breathtaking 55" 4K Smart TV. Built-in Android TV with access to thousands of apps and games.</p>', 'Stunning 4K HDR display with built-in streaming apps.', '{"Display": "55\\" 4K UHD", "Resolution": "3840\\u00d72160", "Smart Platform": "Android TV", "HDR": "Dolby Vision, HDR10+", "HDMI Ports": "4"}', 1, 699, 899, NULL, 'SKU-ULTRA-SL', 12, 5, 0.0, 1, 1, 0, 1, 4.9, 8, 1617, 393, '2026-07-05 08:17:14.784975', '2026-07-05 08:17:14.784980');
INSERT INTO products (id, name, slug, description, short_desc, specifications, category_id, price, compare_price, cost_price, sku, stock, low_stock_threshold, weight, is_active, is_featured, is_bestseller, is_new_arrival, avg_rating, review_count, view_count, sale_count, created_at, updated_at) VALUES (3, 'Mechanical Gaming Keyboard RGB', 'mechanical-gaming-keyboard-rgb', '<p>Level up your gaming with our mechanical keyboard featuring Cherry MX switches and per-key RGB backlighting.</p>', 'Tactile mechanical switches with per-key RGB lighting.', '{"Switch Type": "Cherry MX Red", "Layout": "Full-size", "Connection": "USB-C", "RGB": "16.8M colors", "Anti-Ghosting": "Yes"}', 1, 79.99, 119.99, NULL, 'SKU-MECHANIC', 67, 5, 0.0, 1, 0, 1, 0, 4.9, 53, 1314, 235, '2026-07-05 08:17:14.787737', '2026-07-05 11:26:36.328594');
INSERT INTO products (id, name, slug, description, short_desc, specifications, category_id, price, compare_price, cost_price, sku, stock, low_stock_threshold, weight, is_active, is_featured, is_bestseller, is_new_arrival, avg_rating, review_count, view_count, sale_count, created_at, updated_at) VALUES (4, 'Premium Cotton Crew T-Shirt', 'premium-cotton-crew-tshirt', '<p>Our premium tee is crafted from 100% GOTS-certified organic cotton. Pre-shrunk and double-stitched for lasting comfort.</p>', '100% organic cotton, sustainably made.', '{"Material": "100% Organic Cotton", "Fit": "Regular", "Care": "Machine wash cold", "Sizes": "XS\\u20133XL"}', 2, 24.99, 39.99, NULL, 'SKU-PREMIUM-', 200, 5, 0.0, 1, 1, 1, 1, 4.3, 25, 87, 36, '2026-07-05 08:17:14.789669', '2026-07-05 08:17:14.789671');
INSERT INTO products (id, name, slug, description, short_desc, specifications, category_id, price, compare_price, cost_price, sku, stock, low_stock_threshold, weight, is_active, is_featured, is_bestseller, is_new_arrival, avg_rating, review_count, view_count, sale_count, created_at, updated_at) VALUES (5, 'Classic Leather Chelsea Boots', 'classic-leather-chelsea-boots', '<p>Timeless Chelsea boot crafted from full-grain leather. Elastic side panels for easy on/off. Rubber lug sole for traction.</p>', 'Genuine leather with elastic side panels.', '{"Material": "Full-grain leather", "Sole": "Rubber lug", "Closure": "Elastic side panels", "Heel": "2 inch block heel"}', 2, 149.99, 220, NULL, 'SKU-CLASSIC-', 35, 5, 0.0, 1, 1, 0, 1, 5.0, 40, 158, 80, '2026-07-05 08:17:14.792433', '2026-07-05 08:17:14.792438');
INSERT INTO products (id, name, slug, description, short_desc, specifications, category_id, price, compare_price, cost_price, sku, stock, low_stock_threshold, weight, is_active, is_featured, is_bestseller, is_new_arrival, avg_rating, review_count, view_count, sale_count, created_at, updated_at) VALUES (6, 'Ergonomic Office Chair Pro', 'ergonomic-office-chair-pro', '<p>Designed for all-day comfort, our ergonomic chair features a breathable mesh back, adjustable lumbar support, and multi-axis armrests.</p>', 'Lumbar support, adjustable armrests, breathable mesh.', '{"Back": "Breathable mesh", "Seat Height": "17\\u201321 inch", "Weight Capacity": "300 lbs", "Armrests": "4D adjustable", "Warranty": "5 years"}', 3, 349.99, 499.99, NULL, 'SKU-ERGONOMI', 20, 5, 0.0, 1, 1, 1, 0, 4.0, 87, 1469, 159, '2026-07-05 08:17:14.795236', '2026-07-05 08:17:14.795240');
INSERT INTO products (id, name, slug, description, short_desc, specifications, category_id, price, compare_price, cost_price, sku, stock, low_stock_threshold, weight, is_active, is_featured, is_bestseller, is_new_arrival, avg_rating, review_count, view_count, sale_count, created_at, updated_at) VALUES (7, 'Smart Air Purifier 300 sq ft', 'smart-air-purifier-300sqft', '<p>Breathe cleaner air with our smart purifier. True HEPA H13 filter captures 99.97% of particles. App-controlled and whisper-quiet.</p>', 'HEPA filtration with real-time air quality display.', '{"Coverage": "300 sq ft", "Filter": "True HEPA H13", "Noise": "22dB quiet mode", "Smart": "Wi-Fi + App", "CADR": "200 m\\u00b3/h"}', 3, 189.99, 249.99, NULL, 'SKU-SMART-AI', 30, 5, 0.0, 1, 0, 1, 1, 4.7, 43, 1209, 151, '2026-07-05 08:17:14.797075', '2026-07-05 08:17:14.797078');
INSERT INTO products (id, name, slug, description, short_desc, specifications, category_id, price, compare_price, cost_price, sku, stock, low_stock_threshold, weight, is_active, is_featured, is_bestseller, is_new_arrival, avg_rating, review_count, view_count, sale_count, created_at, updated_at) VALUES (8, 'Pro Running Shoes Ultralight', 'pro-running-shoes-ultralight', '<p>Designed for serious runners. Our carbon plate technology delivers exceptional energy return and propulsion for your best race day performance.</p>', 'Carbon fibre plate for elite energy return.', '{"Weight": "225g (UK9)", "Drop": "8mm", "Upper": "Engineered mesh", "Sole": "Carbon fibre plate", "Midsole": "Responsive foam"}', 4, 119.99, 169.99, NULL, 'SKU-PRO-RUNN', 80, 5, 0.0, 1, 1, 1, 0, 4.3, 26, 541, 451, '2026-07-05 08:17:14.798887', '2026-07-05 08:17:14.798891');
INSERT INTO products (id, name, slug, description, short_desc, specifications, category_id, price, compare_price, cost_price, sku, stock, low_stock_threshold, weight, is_active, is_featured, is_bestseller, is_new_arrival, avg_rating, review_count, view_count, sale_count, created_at, updated_at) VALUES (9, 'Clean Code: A Handbook', 'clean-code-handbook', '<p>Robert C. Martin''s legendary guide to writing clean, maintainable code. A must-read for professional software developers at any level.</p>', 'Essential reading for every developer.', '{"Author": "Robert C. Martin", "Pages": "464", "Publisher": "Prentice Hall", "ISBN": "978-0132350884", "Format": "Paperback"}', 5, 34.99, NULL, NULL, 'SKU-CLEAN-CO', 150, 5, 0.0, 1, 0, 1, 0, 3.8, 114, 1122, 118, '2026-07-05 08:17:14.800932', '2026-07-05 08:17:14.800934');
INSERT INTO products (id, name, slug, description, short_desc, specifications, category_id, price, compare_price, cost_price, sku, stock, low_stock_threshold, weight, is_active, is_featured, is_bestseller, is_new_arrival, avg_rating, review_count, view_count, sale_count, created_at, updated_at) VALUES (10, 'Vitamin C Brightening Serum', 'vitamin-c-brightening-serum', '<p>Our powerful antioxidant serum combines 20% Vitamin C, hyaluronic acid, and niacinamide to brighten, hydrate, and even skin tone.</p>', '20% Vitamin C + Hyaluronic Acid for radiant skin.', '{"Key Ingredient": "20% L-Ascorbic Acid", "Skin Type": "All skin types", "Size": "30ml", "Free From": "Parabens, SLS", "SPF": "Not included"}', 6, 42, 65, NULL, 'SKU-VITAMIN-', 95, 5, 0.0, 1, 1, 1, 1, 4.4, 7, 177, 169, '2026-07-05 08:17:14.802642', '2026-07-05 08:17:14.802645');
INSERT INTO products (id, name, slug, description, short_desc, specifications, category_id, price, compare_price, cost_price, sku, stock, low_stock_threshold, weight, is_active, is_featured, is_bestseller, is_new_arrival, avg_rating, review_count, view_count, sale_count, created_at, updated_at) VALUES (11, 'STEM Robot Builder Kit', 'stem-robot-builder-kit', '<p>Inspire young minds with this hands-on robotics kit. Build and program your own robot with step-by-step instructions and an intuitive coding app.</p>', 'Educational robotics kit for ages 8+.', '{"Age Range": "8\\u201314", "Pieces": "200+", "Battery": "4\\u00d7AA (not included)", "App": "iOS & Android", "Difficulty": "Beginner\\u2013Intermediate"}', 7, 59.99, 79.99, NULL, 'SKU-STEM-ROB', 55, 5, 0.0, 1, 1, 0, 1, 4.9, 110, 369, 51, '2026-07-05 08:17:14.804151', '2026-07-05 08:17:14.804154');
INSERT INTO products (id, name, slug, description, short_desc, specifications, category_id, price, compare_price, cost_price, sku, stock, low_stock_threshold, weight, is_active, is_featured, is_bestseller, is_new_arrival, avg_rating, review_count, view_count, sale_count, created_at, updated_at) VALUES (12, 'Organic Green Tea (100 bags)', 'organic-green-tea-100-bags', '<p>Premium USDA-certified organic green tea from the Darjeeling highlands. Individually wrapped for freshness. Rich in antioxidants.</p>', 'USDA certified organic, single-origin leaves.', '{"Origin": "Darjeeling, India", "Certification": "USDA Organic", "Count": "100 bags", "Caffeine": "Low", "Packaging": "Eco-friendly box"}', 8, 14.99, 19.99, NULL, 'SKU-ORGANIC-', 300, 5, 0.0, 1, 0, 1, 0, 5.0, 1, 259, 30, '2026-07-05 08:17:14.805634', '2026-07-05 11:28:19.569573');

-- Table: carts
CREATE TABLE carts (
	id INTEGER NOT NULL, 
	user_id INTEGER NOT NULL, 
	created_at DATETIME, 
	updated_at DATETIME, 
	PRIMARY KEY (id), 
	UNIQUE (user_id), 
	FOREIGN KEY(user_id) REFERENCES users (id)
);
INSERT INTO carts (id, user_id, created_at, updated_at) VALUES (1, 3, '2026-07-05 09:12:50.784703', '2026-07-05 09:12:50.784712');

-- Table: orders
CREATE TABLE orders (
	id INTEGER NOT NULL, 
	order_number VARCHAR(20) NOT NULL, 
	user_id INTEGER NOT NULL, 
	status VARCHAR(20), 
	subtotal NUMERIC(10, 2) NOT NULL, 
	tax_amount NUMERIC(10, 2), 
	shipping_cost NUMERIC(10, 2), 
	discount_amount NUMERIC(10, 2), 
	grand_total NUMERIC(10, 2) NOT NULL, 
	coupon_id INTEGER, 
	coupon_code VARCHAR(50), 
	payment_method VARCHAR(50), 
	payment_status VARCHAR(20), 
	payment_id VARCHAR(200), 
	notes TEXT, 
	tracking_number VARCHAR(100), 
	ship_name VARCHAR(100), 
	ship_address VARCHAR(300), 
	ship_city VARCHAR(100), 
	ship_state VARCHAR(100), 
	ship_zip VARCHAR(20), 
	ship_country VARCHAR(100), 
	ship_phone VARCHAR(20), 
	created_at DATETIME, 
	updated_at DATETIME, 
	PRIMARY KEY (id), 
	UNIQUE (order_number), 
	FOREIGN KEY(user_id) REFERENCES users (id), 
	FOREIGN KEY(coupon_id) REFERENCES coupons (id)
);
INSERT INTO orders (id, order_number, user_id, status, subtotal, tax_amount, shipping_cost, discount_amount, grand_total, coupon_id, coupon_code, payment_method, payment_status, payment_id, notes, tracking_number, ship_name, ship_address, ship_city, ship_state, ship_zip, ship_country, ship_phone, created_at, updated_at) VALUES (1, 'ORDEGXSNWZ2', 3, 'cancelled', 159.98, 12.8, 0, 0, 172.78, NULL, NULL, 'cod', 'pending', NULL, '', NULL, 'john', 'nlkl;', 'huh', ',l,l,;''lo', 'mkl', 'china', '345858411546', '2026-07-05 11:25:10.467454', '2026-07-05 11:26:36.317768');

-- Table: addresses
CREATE TABLE addresses (
	id INTEGER NOT NULL, 
	user_id INTEGER NOT NULL, 
	label VARCHAR(50), 
	full_name VARCHAR(100) NOT NULL, 
	phone VARCHAR(20) NOT NULL, 
	address_line1 VARCHAR(200) NOT NULL, 
	address_line2 VARCHAR(200), 
	city VARCHAR(100) NOT NULL, 
	state VARCHAR(100) NOT NULL, 
	zip_code VARCHAR(20) NOT NULL, 
	country VARCHAR(100), 
	is_default TINYINT(1), 
	created_at DATETIME, 
	PRIMARY KEY (id), 
	FOREIGN KEY(user_id) REFERENCES users (id)
);

-- Table: product_tags
CREATE TABLE product_tags (
	product_id INTEGER NOT NULL, 
	tag_id INTEGER NOT NULL, 
	PRIMARY KEY (product_id, tag_id), 
	FOREIGN KEY(product_id) REFERENCES products (id), 
	FOREIGN KEY(tag_id) REFERENCES tags (id)
);

-- Table: product_images
CREATE TABLE product_images (
	id INTEGER NOT NULL, 
	product_id INTEGER NOT NULL, 
	image_url VARCHAR(200) NOT NULL, 
	alt_text VARCHAR(200), 
	is_primary TINYINT(1), 
	sort_order INTEGER, 
	PRIMARY KEY (id), 
	FOREIGN KEY(product_id) REFERENCES products (id)
);
INSERT INTO product_images (id, product_id, image_url, alt_text, is_primary, sort_order) VALUES (1, 1, 'images/products/headphones.svg', 'Pro Wireless Headphones X1', 1, 0);
INSERT INTO product_images (id, product_id, image_url, alt_text, is_primary, sort_order) VALUES (2, 2, 'images/products/smart-tv.svg', 'Ultra Slim 4K Smart TV 55"', 1, 0);
INSERT INTO product_images (id, product_id, image_url, alt_text, is_primary, sort_order) VALUES (3, 3, 'images/products/keyboard.svg', 'Mechanical Gaming Keyboard RGB', 1, 0);
INSERT INTO product_images (id, product_id, image_url, alt_text, is_primary, sort_order) VALUES (4, 4, 'images/products/shirt.svg', 'Premium Cotton Crew T-Shirt', 1, 0);
INSERT INTO product_images (id, product_id, image_url, alt_text, is_primary, sort_order) VALUES (5, 5, 'images/products/boots.svg', 'Classic Leather Chelsea Boots', 1, 0);
INSERT INTO product_images (id, product_id, image_url, alt_text, is_primary, sort_order) VALUES (6, 6, 'images/products/chair.svg', 'Ergonomic Office Chair Pro', 1, 0);
INSERT INTO product_images (id, product_id, image_url, alt_text, is_primary, sort_order) VALUES (7, 7, 'images/products/air-purifier.svg', 'Smart Air Purifier 300 sq ft', 1, 0);
INSERT INTO product_images (id, product_id, image_url, alt_text, is_primary, sort_order) VALUES (8, 8, 'images/products/running-shoes.svg', 'Pro Running Shoes Ultralight', 1, 0);
INSERT INTO product_images (id, product_id, image_url, alt_text, is_primary, sort_order) VALUES (9, 9, 'images/products/book.svg', 'Clean Code: A Handbook', 1, 0);
INSERT INTO product_images (id, product_id, image_url, alt_text, is_primary, sort_order) VALUES (10, 10, 'images/products/serum.svg', 'Vitamin C Brightening Serum', 1, 0);
INSERT INTO product_images (id, product_id, image_url, alt_text, is_primary, sort_order) VALUES (11, 11, 'images/products/robot-kit.svg', 'STEM Robot Builder Kit', 1, 0);
INSERT INTO product_images (id, product_id, image_url, alt_text, is_primary, sort_order) VALUES (12, 12, 'images/products/green-tea.svg', 'Organic Green Tea (100 bags)', 1, 0);

-- Table: cart_items
CREATE TABLE cart_items (
	id INTEGER NOT NULL, 
	cart_id INTEGER NOT NULL, 
	product_id INTEGER NOT NULL, 
	quantity INTEGER NOT NULL, 
	added_at DATETIME, 
	PRIMARY KEY (id), 
	UNIQUE (cart_id, product_id), 
	FOREIGN KEY(cart_id) REFERENCES carts (id), 
	FOREIGN KEY(product_id) REFERENCES products (id)
);

-- Table: order_items
CREATE TABLE order_items (
	id INTEGER NOT NULL, 
	order_id INTEGER NOT NULL, 
	product_id INTEGER NOT NULL, 
	product_name VARCHAR(200) NOT NULL, 
	product_sku VARCHAR(100), 
	quantity INTEGER NOT NULL, 
	unit_price NUMERIC(10, 2) NOT NULL, 
	line_total NUMERIC(10, 2) NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(order_id) REFERENCES orders (id), 
	FOREIGN KEY(product_id) REFERENCES products (id)
);
INSERT INTO order_items (id, order_id, product_id, product_name, product_sku, quantity, unit_price, line_total) VALUES (1, 1, 3, 'Mechanical Gaming Keyboard RGB', 'SKU-MECHANIC', 2, 79.99, 159.98);

-- Table: wishlists
CREATE TABLE wishlists (
	id INTEGER NOT NULL, 
	user_id INTEGER NOT NULL, 
	product_id INTEGER NOT NULL, 
	added_at DATETIME, 
	PRIMARY KEY (id), 
	UNIQUE (user_id, product_id), 
	FOREIGN KEY(user_id) REFERENCES users (id), 
	FOREIGN KEY(product_id) REFERENCES products (id)
);
INSERT INTO wishlists (id, user_id, product_id, added_at) VALUES (1, 3, 11, '2026-07-06 16:09:42.691456');

-- Table: reviews
CREATE TABLE reviews (
	id INTEGER NOT NULL, 
	product_id INTEGER NOT NULL, 
	user_id INTEGER NOT NULL, 
	rating INTEGER NOT NULL, 
	title VARCHAR(200), 
	body TEXT NOT NULL, 
	is_approved TINYINT(1), 
	is_verified TINYINT(1), 
	helpful_votes INTEGER, 
	created_at DATETIME, 
	PRIMARY KEY (id), 
	UNIQUE (product_id, user_id), 
	FOREIGN KEY(product_id) REFERENCES products (id), 
	FOREIGN KEY(user_id) REFERENCES users (id)
);
INSERT INTO reviews (id, product_id, user_id, rating, title, body, is_approved, is_verified, helpful_votes, created_at) VALUES (1, 12, 3, 5, '', 'good product
', 1, 0, 0, '2026-07-05 11:28:19.530470');
