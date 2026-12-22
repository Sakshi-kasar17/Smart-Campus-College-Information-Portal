from datetime import datetime
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from sqlalchemy import or_
from app import db
from app.models import User, Department, Notice, StudentResource
from app.forms import LoginForm, RegisterForm
from app.utils.helpers import log_activity, safe_redirect_target

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("admin.dashboard") if current_user.is_admin else url_for("main.index"))

    form = LoginForm()
    if form.validate_on_submit():
        ident = form.identifier.data.strip()
        user = User.query.filter(
            or_(User.username == ident, User.email == ident.lower())
        ).first()
        if user and user.check_password(form.password.data):
            if not user.is_active:
                flash("Your account has been deactivated. Contact the administrator.", "danger")
                return render_template("auth/login.html", form=form)
            login_user(user, remember=form.remember_me.data)
            user.last_login = datetime.utcnow()
            db.session.commit()
            log_activity("USER_LOGIN", "User", user.id, f"{user.username} ({user.role}) signed in.")
            flash(f"Welcome back, {user.full_name}!", "success")
            next_page = request.args.get("next")
            fallback = url_for("admin.dashboard") if user.is_admin else url_for("main.index")
            return redirect(safe_redirect_target(next_page, fallback))
        flash("Invalid username/email or password. Please try again.", "danger")

    return render_template("auth/login.html", form=form)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("main.index"))

    form = RegisterForm()
    depts = Department.query.order_by(Department.name.asc()).all()
    form.department_id.choices = [(0, "Select Department")] + [(d.id, d.name) for d in depts]

    if form.validate_on_submit():
        username = form.username.data.strip().lower()
        email = form.email.data.strip().lower()
        if User.query.filter_by(username=username).first():
            flash("That username is already taken. Please choose another.", "danger")
            return render_template("auth/register.html", form=form)
        if User.query.filter_by(email=email).first():
            flash("An account with this email already exists.", "danger")
            return render_template("auth/register.html", form=form)

        user = User(
            full_name=form.full_name.data.strip(),
            username=username,
            email=email,
            role="student",
            department_id=form.department_id.data if form.department_id.data else None,
            roll_or_emp_id=(form.roll_or_emp_id.data or "").strip(),
        )
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        log_activity("STUDENT_REGISTERED", "User", user.id, f"Registered student account {user.username}.")
        flash("Account created successfully! Please sign in with your credentials.", "success")
        return redirect(url_for("auth.login"))

    return render_template("auth/register.html", form=form)


@auth_bp.route("/logout", methods=["POST", "GET"])
@login_required
def logout():
    log_activity("USER_LOGOUT", "User", current_user.id, f"{current_user.username} signed out.")
    logout_user()
    flash("You have been signed out securely.", "info")
    return redirect(url_for("main.index"))


@auth_bp.route("/profile")
@login_required
def profile():
    my_notices = Notice.query.filter_by(author_id=current_user.id).order_by(Notice.publish_date.desc()).limit(10).all()
    my_resources = StudentResource.query.filter_by(uploaded_by=current_user.id).order_by(StudentResource.created_at.desc()).limit(10).all()
    return render_template("auth/profile.html", my_notices=my_notices, my_resources=my_resources)
