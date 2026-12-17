"""
Flask E-Commerce Store - Authentication Blueprint
Handles register, login, logout, email verification,
forgot/reset password flows.
"""

from datetime import datetime, timezone
from flask import (Blueprint, render_template, redirect, url_for,
                   flash, request, current_app)
from flask_login import login_user, logout_user, login_required, current_user
from models import db, User
from forms import (RegistrationForm, LoginForm, ForgotPasswordForm,
                   ResetPasswordForm, ChangePasswordForm)
from utils import get_or_create_cart

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


# ─── Register ─────────────────────────────────────────────────────────────────

@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("main.home"))

    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(
            first_name=form.first_name.data.strip(),
            last_name =form.last_name.data.strip(),
            username  =form.username.data.strip(),
            email     =form.email.data.lower().strip(),
            phone     =form.phone.data.strip() if form.phone.data else None,
            is_verified=True,  # Auto-verify in dev; set False when mail is configured
        )
        user.set_password(form.password.data)
        user.generate_verify_token()
        db.session.add(user)
        db.session.commit()
        # Create an empty cart for the new user
        get_or_create_cart(user)
        flash("Account created successfully! Please sign in.", "success")
        return redirect(url_for("auth.login"))

    return render_template("auth/register.html", form=form, title="Create Account")


# ─── Login ────────────────────────────────────────────────────────────────────

@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.home"))

    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data.lower().strip()).first()
        if user and user.check_password(form.password.data):
            if not user.is_active:
                flash("Your account has been suspended. Please contact support.", "danger")
                return redirect(url_for("auth.login"))
            login_user(user, remember=form.remember.data)
            user.last_login = datetime.now(timezone.utc).replace(tzinfo=None)
            db.session.commit()
            next_page = request.args.get("next")
            flash(f"Welcome back, {user.first_name}!", "success")
            return redirect(next_page or url_for("main.home"))
        flash("Invalid email or password.", "danger")

    return render_template("auth/login.html", form=form, title="Sign In")


# ─── Logout ───────────────────────────────────────────────────────────────────

@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been signed out.", "info")
    return redirect(url_for("main.home"))


# ─── Email Verification ───────────────────────────────────────────────────────

@auth_bp.route("/verify/<token>")
def verify_email(token):
    user = User.query.filter_by(verify_token=token).first()
    if not user:
        flash("Invalid or expired verification link.", "danger")
        return redirect(url_for("auth.login"))
    user.is_verified  = True
    user.verify_token = None
    db.session.commit()
    flash("Email verified! You can now sign in.", "success")
    return redirect(url_for("auth.login"))


@auth_bp.route("/unverified")
@login_required
def unverified():
    return render_template("auth/unverified.html", title="Verify Email")


# ─── Forgot Password ──────────────────────────────────────────────────────────

@auth_bp.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    if current_user.is_authenticated:
        return redirect(url_for("main.home"))

    form = ForgotPasswordForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data.lower().strip()).first()
        if user:
            token = user.generate_reset_token()
            db.session.commit()
            # In production, send the reset email here via Flask-Mail
            # For demo, flash the reset link directly
            reset_url = url_for("auth.reset_password", token=token, _external=True)
            flash(f"Password reset link (demo): {reset_url}", "info")
        else:
            # Generic message to prevent user enumeration
            flash("If that email exists, a reset link has been sent.", "info")
        return redirect(url_for("auth.login"))

    return render_template("auth/forgot_password.html", form=form, title="Forgot Password")


# ─── Reset Password ───────────────────────────────────────────────────────────

@auth_bp.route("/reset-password/<token>", methods=["GET", "POST"])
def reset_password(token):
    user = User.query.filter_by(reset_token=token).first()
    now  = datetime.now(timezone.utc).replace(tzinfo=None)
    if not user or (user.reset_expires and now > user.reset_expires):
        flash("This reset link is invalid or has expired.", "danger")
        return redirect(url_for("auth.forgot_password"))

    form = ResetPasswordForm()
    if form.validate_on_submit():
        user.set_password(form.password.data)
        user.reset_token   = None
        user.reset_expires = None
        db.session.commit()
        flash("Password reset successful. Please sign in.", "success")
        return redirect(url_for("auth.login"))

    return render_template("auth/reset_password.html", form=form, token=token, title="Reset Password")


# ─── Change Password ──────────────────────────────────────────────────────────

@auth_bp.route("/change-password", methods=["GET", "POST"])
@login_required
def change_password():
    form = ChangePasswordForm()
    if form.validate_on_submit():
        if not current_user.check_password(form.current.data):
            flash("Current password is incorrect.", "danger")
        else:
            current_user.set_password(form.password.data)
            db.session.commit()
            flash("Password changed successfully.", "success")
            return redirect(url_for("main.dashboard"))

    return render_template("auth/change_password.html", form=form, title="Change Password")
