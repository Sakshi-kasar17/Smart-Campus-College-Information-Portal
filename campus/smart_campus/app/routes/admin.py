from datetime import date
from flask import Blueprint, render_template, redirect, url_for, flash, request
from sqlalchemy import func
from app import db
from app.models import (
    Department,
    Faculty,
    Notice,
    AcademicEvent,
    Facility,
    StudentResource,
    CollegeEvent,
    User,
    ActivityLog,
)
from app.forms import AdminCreateUserForm
from app.utils.helpers import admin_required, log_activity

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.route("/")
@admin_required
def dashboard():
    today = date.today()
    kpis = {
        "departments": Department.query.count(),
        "faculty": Faculty.query.count(),
        "notices": Notice.query.count(),
        "upcoming_events": CollegeEvent.query.filter(CollegeEvent.event_date >= today).count(),
        "resources": StudentResource.query.count(),
        "facilities": Facility.query.count(),
        "users": User.query.count(),
        "total_downloads": db.session.query(func.coalesce(func.sum(StudentResource.download_count), 0)).scalar() or 0,
    }

    recent_logs = ActivityLog.query.order_by(ActivityLog.created_at.desc()).limit(10).all()
    latest_notices = Notice.query.order_by(Notice.publish_date.desc()).limit(5).all()
    upcoming_calendar = (
        AcademicEvent.query.filter(AcademicEvent.start_date >= today)
        .order_by(AcademicEvent.start_date.asc())
        .limit(6)
        .all()
    )

    # Chart.js real database analytics
    notice_cats = (
        db.session.query(Notice.category, func.count(Notice.id))
        .group_by(Notice.category)
        .all()
    )
    res_cats = (
        db.session.query(StudentResource.category, func.count(StudentResource.id))
        .group_by(StudentResource.category)
        .all()
    )
    dept_stats = Department.query.order_by(Department.student_count.desc()).all()

    chart_data = {
        "notice_labels": [r[0] for r in notice_cats],
        "notice_values": [r[1] for r in notice_cats],
        "resource_labels": [r[0] for r in res_cats],
        "resource_values": [r[1] for r in res_cats],
        "dept_labels": [d.code for d in dept_stats],
        "dept_students": [d.student_count or 0 for d in dept_stats],
        "dept_faculty": [d.faculty_members.count() for d in dept_stats],
    }

    return render_template(
        "admin/dashboard.html",
        kpis=kpis,
        recent_logs=recent_logs,
        latest_notices=latest_notices,
        upcoming_calendar=upcoming_calendar,
        chart_data=chart_data,
    )


@admin_bp.route("/users", methods=["GET", "POST"])
@admin_required
def users():
    form = AdminCreateUserForm()
    depts = Department.query.order_by(Department.name.asc()).all()
    form.department_id.choices = [(0, "None / All")] + [(d.id, d.name) for d in depts]

    if form.validate_on_submit():
        username = form.username.data.strip().lower()
        email = form.email.data.strip().lower()
        if User.query.filter_by(username=username).first() or User.query.filter_by(email=email).first():
            flash("A user with that username or email already exists.", "danger")
        else:
            user = User(
                full_name=form.full_name.data.strip(),
                username=username,
                email=email,
                role=form.role.data,
                department_id=form.department_id.data if form.department_id.data else None,
                roll_or_emp_id=(form.roll_or_emp_id.data or "").strip(),
            )
            user.set_password(form.password.data)
            db.session.add(user)
            db.session.commit()
            log_activity("CREATED_USER", "User", user.id, f"Created {user.role} account {user.username}.")
            flash(f"User '{user.username}' created successfully.", "success")
            return redirect(url_for("admin.users"))

    role_filter = request.args.get("role", "").strip()
    query = User.query
    if role_filter in ("admin", "faculty", "student"):
        query = query.filter_by(role=role_filter)
    all_users = query.order_by(User.created_at.desc()).all()
    return render_template("admin/users.html", users=all_users, form=form, role_filter=role_filter)


@admin_bp.route("/users/<int:user_id>/toggle", methods=["POST"])
@admin_required
def toggle_user(user_id):
    user = db.get_or_404(User, user_id)
    if user.username == "admin":
        flash("Primary admin account cannot be deactivated.", "warning")
        return redirect(url_for("admin.users"))
    user.is_active = not user.is_active
    db.session.commit()
    state = "activated" if user.is_active else "deactivated"
    log_activity("TOGGLED_USER", "User", user.id, f"Account {user.username} {state}.")
    flash(f"Account '{user.username}' {state}.", "info")
    return redirect(url_for("admin.users"))
