# Ecommerce

# Flask E-Commerce Store 🛍️

A complete, production-ready, fully responsive E-Commerce website built with **Python Flask**.

## ✨ Features

### Frontend

- **HTML5 / CSS3 / Bootstrap 5** — fully responsive for desktop, tablet, and mobile
- **Modern UI** — premium design inspired by Amazon/Flipkart/Shopify with a unique identity
- **Color palette** — Indigo (#6366f1) · Sky Blue · Emerald Green on white
- **Typography** — Poppins (headings) + Inter (body)
- **Dark / Light mode toggle** — persisted to `localStorage`
- **Sticky navigation bar** with mega menu, search autocomplete, cart badge
- **Animations** — hero float, fade-up sections, hover effects, skeleton loaders
- **Bootstrap Icons** throughout

### Backend

- **Python Flask** with Application Factory pattern
- **Flask Blueprints** — `main`, `auth`, `cart`, `admin`
- **Jinja2 templates** — reusable macros and partials
- **Flask-Login** — session management + `remember me`
- **Flask-WTF** — CSRF protection on every form
- **Flask-SQLAlchemy** ORM + **Flask-Migrate**
- **Flask-Bcrypt** — secure password hashing

### Database Models

- `User` · `Category` · `Product` · `ProductImage`
- `Cart` · `CartItem` · `Order` · `OrderItem`
- `Wishlist` · `Review` · `Coupon` · `Address`
- `NewsletterSubscriber` · `ContactMessage`

### Pages & Features

| Page           | Features                                                                                            |
| -------------- | --------------------------------------------------------------------------------------------------- |
| Home           | Hero banner, featured products, bestsellers, new arrivals, categories, testimonials, newsletter CTA |
| Products       | Grid/list view, search, sort, filter by category/price/rating, pagination                           |
| Product Detail | Image gallery, reviews, specs, related products, wishlist, add-to-cart                              |
| Cart           | AJAX qty update, remove, coupon codes, live totals                                                  |
| Checkout       | Saved address fill, payment method selection (Stripe/PayPal/Razorpay/COD)                           |
| Auth           | Register, Login, Logout, Forgot/Reset password, Email verification                                  |
| Dashboard      | Orders, wishlist, addresses, profile, password change                                               |
| Admin          | Dashboard stats, products, categories, orders, users, coupons, reviews, analytics                   |
| Static Pages   | About, Contact, FAQ, Privacy Policy, Terms & Conditions                                             |
| Errors         | Custom 404, 403, 500 pages                                                                          |

### Payments (Design Placeholders)

- **Stripe** — credit/debit card element mount point
- **PayPal** — PayPal button integration point
- **Razorpay** — Razorpay checkout integration point
- **Cash on Delivery** — no gateway required

### Security

- CSRF protection on all forms (Flask-WTF)
- Bcrypt password hashing
- `X-Content-Type-Options`, `X-Frame-Options`, `X-XSS-Protection` headers
- Admin-only decorator for admin routes
- Input validation via WTForms
- HTML sanitization via Bleach
- SQL injection protection via SQLAlchemy ORM

---

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- pip

### Installation

```bash
# 1. Clone / download the project
cd e-commerce_project

# 2. Create a virtual environment
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the application
python app.py
```

> On first run, the database is created and **sample data is seeded automatically**.

Open your browser at **http://localhost:5000**

---

## 🔑 Default Credentials

| Role          | Email                | Password  |
| ------------- | -------------------- | --------- |
| Admin         | admin@watsonmart.com | Admin@123 |
| Demo Customer | demo@watsonmart.com  | Demo@1234 |

Admin Panel: **http://localhost:5000/admin/**

---

## 🗃️ MySQL Setup (optional)

By default the app uses **SQLite** (`instance/ecommerce.db`).  
To switch to MySQL, install the driver and set the env var:

```bash
pip install PyMySQL
# or: pip install mysqlclient

export DATABASE_URL="mysql+pymysql://user:password@localhost/watsonmart_db"
```

Create the database first:

```sql
CREATE DATABASE watsonmart_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

Then run migrations:

```bash
flask db init
flask db migrate -m "initial"
flask db upgrade
python seed.py
```

---

## 🌿 Environment Variables

Create a `.env` file in the project root (optional):

```env
SECRET_KEY=your-super-secret-key-here
DATABASE_URL=sqlite:///ecommerce.db

# Mail (for password reset)
MAIL_SERVER=smtp.gmail.com
MAIL_USERNAME=your@gmail.com
MAIL_PASSWORD=your-app-password

# Stripe
STRIPE_PUBLIC_KEY=pk_test_...
STRIPE_SECRET_KEY=sk_test_...

# PayPal
PAYPAL_CLIENT_ID=...

# Razorpay
RAZORPAY_KEY_ID=rzp_test_...
RAZORPAY_KEY_SECRET=...

# Admin
ADMIN_EMAIL=admin@watsonmart.com
ADMIN_PASSWORD=Admin@123
```

---

## 📁 Folder Structure

```
e-commerce_project/
│
├── app.py              ← Application factory + entry point
├── config.py           ← Development / production / testing configs
├── models.py           ← All SQLAlchemy ORM models
├── forms.py            ← All WTForms form classes
├── routes.py           ← Main blueprint (home, products, dashboard, …)
├── auth.py             ← Auth blueprint (login, register, forgot password, …)
├── cart.py             ← Cart & checkout blueprint
├── admin.py            ← Admin blueprint
├── utils.py            ← Helpers: slugify, uploads, template filters, …
├── seed.py             ← Sample data seeder
├── requirements.txt
│
├── static/
│   ├── css/style.css   ← Main stylesheet
│   ├── js/main.js      ← Main JavaScript
│   ├── images/         ← Static images
│   └── uploads/        ← User-uploaded files
│
├── templates/
│   ├── base.html
│   ├── home.html
│   ├── products.html
│   ├── product_detail.html
│   ├── cart.html
│   ├── checkout.html
│   ├── order_confirmation.html
│   ├── wishlist.html
│   ├── auth/           ← login, register, forgot_password, …
│   ├── dashboard/      ← index, orders, profile, addresses, …
│   ├── admin/          ← dashboard, products, orders, users, …
│   ├── pages/          ← about, contact, faq, privacy, terms
│   └── errors/         ← 404, 403, 500
│
└── instance/
    └── ecommerce.db    ← SQLite database (auto-created)
```

---

## 🛒 Coupon Codes (from seeder)

| Code      | Type  | Value         | Min Order    |
| --------- | ----- | ------------- | ------------ |
| WELCOME10 | %     | 10%           | $0           |
| SAVE20    | %     | 20%           | $50          |
| FLAT15    | Fixed | $15           | $30          |
| FREESHIP  | %     | 100% shipping | $0 (max $10) |

---

## 📝 Tech Stack

| Layer      | Technology                     |
| ---------- | ------------------------------ |
| Backend    | Python 3.10+ / Flask 3.0       |
| ORM        | SQLAlchemy / Flask-SQLAlchemy  |
| Migrations | Flask-Migrate / Alembic        |
| Auth       | Flask-Login + Flask-Bcrypt     |
| Forms      | Flask-WTF + WTForms            |
| Templates  | Jinja2                         |
| Database   | SQLite (dev) / MySQL (prod)    |
| Frontend   | Bootstrap 5 + Bootstrap Icons  |
| Fonts      | Poppins + Inter (Google Fonts) |
| JavaScript | Vanilla ES2020                 |

---

## 🏗️ Architecture

The project follows **MVC architecture** using Flask Blueprints:

- **Models** (`models.py`) — SQLAlchemy ORM entities
- **Views / Controllers** (`routes.py`, `auth.py`, `cart.py`, `admin.py`) — route handlers
- **Templates** (`templates/`) — Jinja2 presentation layer
- **Forms** (`forms.py`) — input validation layer

---

## 📜 License

MIT License — free to use and modify for personal and commercial projects.

---

_Built with Python Flask — WatsonMart © 2024_
