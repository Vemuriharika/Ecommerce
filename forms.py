"""
Flask E-Commerce Store - WTForms Definitions
All forms used across the application.
"""

from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import (
    StringField, PasswordField, BooleanField, TextAreaField,
    SelectField, IntegerField, FloatField, HiddenField, DecimalField,
    SubmitField, EmailField, TelField, URLField
)
from wtforms.validators import (
    DataRequired, Email, Length, EqualTo, Optional,
    NumberRange, ValidationError, Regexp
)
from models import User


# ─── Authentication Forms ─────────────────────────────────────────────────────

class RegistrationForm(FlaskForm):
    first_name = StringField("First Name",
        validators=[DataRequired(), Length(2, 50)])
    last_name  = StringField("Last Name",
        validators=[DataRequired(), Length(2, 50)])
    username   = StringField("Username",
        validators=[DataRequired(), Length(3, 80),
                    Regexp(r"^[\w.]+$", message="Letters, numbers, dots and underscores only.")])
    email      = EmailField("Email",
        validators=[DataRequired(), Email(), Length(max=120)])
    phone      = TelField("Phone Number",
        validators=[Optional(), Length(max=20)])
    password   = PasswordField("Password",
        validators=[DataRequired(), Length(min=8, max=128),
                    Regexp(r"(?=.*[A-Z])(?=.*[0-9])", message="Must include an uppercase letter and a number.")])
    confirm    = PasswordField("Confirm Password",
        validators=[DataRequired(), EqualTo("password", message="Passwords must match.")])
    agree      = BooleanField("I agree to the Terms & Conditions",
        validators=[DataRequired(message="You must accept the terms.")])
    submit     = SubmitField("Create Account")

    def validate_email(self, field):
        if User.query.filter_by(email=field.data.lower()).first():
            raise ValidationError("An account with this email already exists.")

    def validate_username(self, field):
        if User.query.filter_by(username=field.data).first():
            raise ValidationError("Username is already taken.")


class LoginForm(FlaskForm):
    email    = EmailField("Email",
        validators=[DataRequired(), Email()])
    password = PasswordField("Password",
        validators=[DataRequired()])
    remember = BooleanField("Keep me signed in")
    submit   = SubmitField("Sign In")


class ForgotPasswordForm(FlaskForm):
    email  = EmailField("Email Address",
        validators=[DataRequired(), Email()])
    submit = SubmitField("Send Reset Link")


class ResetPasswordForm(FlaskForm):
    password = PasswordField("New Password",
        validators=[DataRequired(), Length(min=8, max=128),
                    Regexp(r"(?=.*[A-Z])(?=.*[0-9])", message="Must include an uppercase letter and a number.")])
    confirm  = PasswordField("Confirm New Password",
        validators=[DataRequired(), EqualTo("password")])
    submit   = SubmitField("Reset Password")


class ChangePasswordForm(FlaskForm):
    current  = PasswordField("Current Password",    validators=[DataRequired()])
    password = PasswordField("New Password",
        validators=[DataRequired(), Length(min=8, max=128)])
    confirm  = PasswordField("Confirm New Password",
        validators=[DataRequired(), EqualTo("password")])
    submit   = SubmitField("Update Password")


# ─── Profile Forms ────────────────────────────────────────────────────────────

class EditProfileForm(FlaskForm):
    first_name = StringField("First Name", validators=[DataRequired(), Length(2, 50)])
    last_name  = StringField("Last Name",  validators=[DataRequired(), Length(2, 50)])
    username   = StringField("Username",   validators=[DataRequired(), Length(3, 80)])
    phone      = TelField("Phone",         validators=[Optional(), Length(max=20)])
    avatar     = FileField("Profile Picture",
        validators=[Optional(), FileAllowed(["jpg","jpeg","png","gif","webp"], "Images only.")])
    submit     = SubmitField("Save Changes")


class AddressForm(FlaskForm):
    label         = SelectField("Label", choices=[("Home","Home"),("Work","Work"),("Other","Other")])
    full_name     = StringField("Full Name",      validators=[DataRequired(), Length(max=100)])
    phone         = TelField("Phone",             validators=[DataRequired(), Length(max=20)])
    address_line1 = StringField("Address Line 1", validators=[DataRequired(), Length(max=200)])
    address_line2 = StringField("Address Line 2", validators=[Optional(), Length(max=200)])
    city          = StringField("City",           validators=[DataRequired(), Length(max=100)])
    state         = StringField("State",          validators=[DataRequired(), Length(max=100)])
    zip_code      = StringField("ZIP Code",       validators=[DataRequired(), Length(max=20)])
    country       = StringField("Country",        validators=[DataRequired(), Length(max=100)])
    is_default    = BooleanField("Set as default address")
    submit        = SubmitField("Save Address")


# ─── Review Form ──────────────────────────────────────────────────────────────

class ReviewForm(FlaskForm):
    rating = SelectField("Rating",
        choices=[(5,"5 - Excellent"),(4,"4 - Good"),(3,"3 - Average"),(2,"2 - Poor"),(1,"1 - Terrible")],
        coerce=int, validators=[DataRequired()])
    title  = StringField("Review Title", validators=[Optional(), Length(max=200)])
    body   = TextAreaField("Your Review", validators=[DataRequired(), Length(min=10, max=2000)])
    submit = SubmitField("Submit Review")


# ─── Checkout Form ────────────────────────────────────────────────────────────

class CheckoutForm(FlaskForm):
    # Shipping address
    ship_name    = StringField("Full Name",      validators=[DataRequired(), Length(max=100)])
    ship_phone   = TelField("Phone",             validators=[DataRequired(), Length(max=20)])
    ship_address = StringField("Street Address", validators=[DataRequired(), Length(max=300)])
    ship_city    = StringField("City",           validators=[DataRequired(), Length(max=100)])
    ship_state   = StringField("State",          validators=[DataRequired(), Length(max=100)])
    ship_zip     = StringField("ZIP Code",       validators=[DataRequired(), Length(max=20)])
    ship_country = StringField("Country",        validators=[DataRequired(), Length(max=100)])
    # Payment
    payment_method = SelectField("Payment Method",
        choices=[("stripe","Credit / Debit Card (Stripe)"),
                 ("paypal","PayPal"),
                 ("razorpay","Razorpay"),
                 ("cod","Cash on Delivery")],
        validators=[DataRequired()])
    notes  = TextAreaField("Order Notes", validators=[Optional(), Length(max=500)])
    submit = SubmitField("Place Order")


# ─── Coupon Form ─────────────────────────────────────────────────────────────

class CouponForm(FlaskForm):
    code   = StringField("Coupon Code", validators=[DataRequired(), Length(max=50)])
    submit = SubmitField("Apply")


# ─── Newsletter Form ──────────────────────────────────────────────────────────

class NewsletterForm(FlaskForm):
    email  = EmailField("Email Address", validators=[DataRequired(), Email()])
    submit = SubmitField("Subscribe")


# ─── Contact Form ─────────────────────────────────────────────────────────────

class ContactForm(FlaskForm):
    name    = StringField("Your Name",    validators=[DataRequired(), Length(max=100)])
    email   = EmailField("Your Email",    validators=[DataRequired(), Email()])
    subject = StringField("Subject",      validators=[DataRequired(), Length(max=200)])
    message = TextAreaField("Message",    validators=[DataRequired(), Length(min=20, max=2000)])
    submit  = SubmitField("Send Message")


# ─── Search Form ─────────────────────────────────────────────────────────────

class SearchForm(FlaskForm):
    q      = StringField("Search", validators=[DataRequired()])
    submit = SubmitField("Search")


# ─── Admin Forms ─────────────────────────────────────────────────────────────

class ProductForm(FlaskForm):
    name          = StringField("Product Name",   validators=[DataRequired(), Length(max=200)])
    short_desc    = StringField("Short Description", validators=[Optional(), Length(max=500)])
    description   = TextAreaField("Description", validators=[DataRequired()])
    specifications = TextAreaField("Specifications (JSON)", validators=[Optional()])
    category_id   = SelectField("Category", coerce=int, validators=[DataRequired()])
    price         = DecimalField("Price",         validators=[DataRequired(), NumberRange(min=0)])
    compare_price = DecimalField("Compare Price (MRP)", validators=[Optional(), NumberRange(min=0)])
    cost_price    = DecimalField("Cost Price",    validators=[Optional(), NumberRange(min=0)])
    sku           = StringField("SKU",            validators=[Optional(), Length(max=100)])
    stock         = IntegerField("Stock",         validators=[DataRequired(), NumberRange(min=0)])
    weight        = FloatField("Weight (kg)",     validators=[Optional(), NumberRange(min=0)])
    is_active     = BooleanField("Active",        default=True)
    is_featured   = BooleanField("Featured")
    is_bestseller = BooleanField("Bestseller")
    is_new_arrival = BooleanField("New Arrival",  default=True)
    images        = FileField("Product Images",
        validators=[Optional(), FileAllowed(["jpg","jpeg","png","gif","webp"], "Images only.")])
    submit        = SubmitField("Save Product")


class CategoryForm(FlaskForm):
    name        = StringField("Category Name", validators=[DataRequired(), Length(max=100)])
    description = TextAreaField("Description", validators=[Optional()])
    icon        = StringField("Bootstrap Icon Class", validators=[Optional(), Length(max=60)])
    is_active   = BooleanField("Active", default=True)
    sort_order  = IntegerField("Sort Order", validators=[Optional()], default=0)
    image       = FileField("Category Image",
        validators=[Optional(), FileAllowed(["jpg","jpeg","png","gif","webp"], "Images only.")])
    submit      = SubmitField("Save Category")


class CouponAdminForm(FlaskForm):
    code           = StringField("Coupon Code",      validators=[DataRequired(), Length(max=50)])
    description    = StringField("Description",      validators=[Optional(), Length(max=200)])
    coupon_type    = SelectField("Type",             choices=[("percentage","Percentage"),("fixed","Fixed Amount")])
    discount_value = DecimalField("Discount Value",  validators=[DataRequired(), NumberRange(min=0)])
    min_order      = DecimalField("Min Order Amount",validators=[Optional(), NumberRange(min=0)])
    max_discount   = DecimalField("Max Discount",    validators=[Optional(), NumberRange(min=0)])
    usage_limit    = IntegerField("Usage Limit",     validators=[Optional(), NumberRange(min=1)])
    is_active      = BooleanField("Active",          default=True)
    submit         = SubmitField("Save Coupon")


class OrderStatusForm(FlaskForm):
    status          = SelectField("Status",
        choices=[("pending","Pending"),("confirmed","Confirmed"),("processing","Processing"),
                 ("shipped","Shipped"),("delivered","Delivered"),("cancelled","Cancelled"),("refunded","Refunded")])
    tracking_number = StringField("Tracking Number", validators=[Optional(), Length(max=100)])
    submit          = SubmitField("Update Order")
