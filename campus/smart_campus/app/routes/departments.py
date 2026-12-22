from flask import Blueprint, render_template, redirect, url_for, flash, current_app, abort
from flask_login import current_user, login_required
from app import db
from app.models import Department, Faculty, Notice, StudentResource, CollegeEvent
from app.forms import DepartmentForm
from app.utils.helpers import (
    admin_required,
    staff_required,
    unique_slug,
    safe_save_file,
    log_activity,
)

departments_bp = Blueprint("departments", __name__, url_prefix="/departments")


@departments_bp.route("/")
def list_departments():
    departments = Department.query.order_by(Department.name.asc()).all()
    return render_template("departments/list.html", departments=departments)


@departments_bp.route("/<slug>")
def detail(slug):
    dept = Department.query.filter_by(slug=slug).first_or_404()
    faculty_list = dept.faculty_members.order_by(Faculty.is_hod.desc(), Faculty.name.asc()).all()
    notices = dept.notices.order_by(Notice.publish_date.desc()).limit(5).all()
    resources = dept.resources.order_by(StudentResource.created_at.desc()).limit(6).all()
    events = dept.college_events.order_by(CollegeEvent.event_date.desc()).limit(4).all()
    can_edit = current_user.is_authenticated and (
        current_user.is_admin or (current_user.is_faculty and current_user.department_id == dept.id)
    )
    return render_template(
        "departments/detail.html",
        dept=dept,
        faculty_list=faculty_list,
        notices=notices,
        resources=resources,
        events=events,
        can_edit=can_edit,
    )


@departments_bp.route("/new", methods=["GET", "POST"])
@admin_required
def create_department():
    form = DepartmentForm()
    if form.validate_on_submit():
        code = form.code.data.strip().upper()
        if Department.query.filter_by(code=code).first():
            flash("A department with that code already exists.", "danger")
            return render_template("departments/form.html", form=form, dept=None)

        image_url = "images/dept_cs.jpg"
        if form.image.data and form.image.data.filename:
            try:
                stored, _, _ = safe_save_file(
                    form.image.data,
                    current_app.config["IMAGE_UPLOAD_FOLDER"],
                    current_app.config["ALLOWED_IMAGE_EXTENSIONS"],
                )
                if stored:
                    image_url = f"uploads/images/{stored}"
            except ValueError as exc:
                flash(str(exc), "danger")
                return render_template("departments/form.html", form=form, dept=None)

        dept = Department(
            code=code,
            name=form.name.data.strip(),
            slug=unique_slug(Department, form.name.data),
            short_desc=form.short_desc.data.strip(),
            description=form.description.data.strip(),
            vision=(form.vision.data or "").strip(),
            mission=(form.mission.data or "").strip(),
            hod_name=form.hod_name.data.strip(),
            hod_email=(form.hod_email.data or "").strip(),
            hod_qualification=(form.hod_qualification.data or "").strip(),
            hod_message=(form.hod_message.data or "").strip(),
            courses_offered=(form.courses_offered.data or "").strip(),
            laboratories=(form.laboratories.data or "").strip(),
            achievements=(form.achievements.data or "").strip(),
            contact_email=(form.contact_email.data or "").strip(),
            contact_phone=(form.contact_phone.data or "").strip(),
            location_building=(form.location_building.data or "").strip(),
            student_count=form.student_count.data or 0,
            established_year=form.established_year.data or 2000,
            image_url=image_url,
        )
        db.session.add(dept)
        db.session.commit()
        log_activity("CREATED_DEPARTMENT", "Department", dept.id, f"Added department {dept.name} ({dept.code}).")
        flash(f"Department '{dept.name}' created successfully.", "success")
        return redirect(url_for("departments.detail", slug=dept.slug))

    return render_template("departments/form.html", form=form, dept=None)


@departments_bp.route("/<int:dept_id>/edit", methods=["GET", "POST"])
@login_required
def edit_department(dept_id):
    dept = db.get_or_404(Department, dept_id)
    if not (current_user.is_admin or (current_user.is_faculty and current_user.department_id == dept.id)):
        abort(403)

    form = DepartmentForm(obj=dept)
    if form.validate_on_submit():
        code = form.code.data.strip().upper()
        conflict = Department.query.filter(Department.code == code, Department.id != dept.id).first()
        if conflict:
            flash("Another department already uses that code.", "danger")
            return render_template("departments/form.html", form=form, dept=dept)

        if form.image.data and form.image.data.filename:
            try:
                stored, _, _ = safe_save_file(
                    form.image.data,
                    current_app.config["IMAGE_UPLOAD_FOLDER"],
                    current_app.config["ALLOWED_IMAGE_EXTENSIONS"],
                )
                if stored:
                    dept.image_url = f"uploads/images/{stored}"
            except ValueError as exc:
                flash(str(exc), "danger")
                return render_template("departments/form.html", form=form, dept=dept)

        dept.code = code
        dept.name = form.name.data.strip()
        dept.slug = unique_slug(Department, form.name.data, instance_id=dept.id)
        dept.short_desc = form.short_desc.data.strip()
        dept.description = form.description.data.strip()
        dept.vision = (form.vision.data or "").strip()
        dept.mission = (form.mission.data or "").strip()
        dept.hod_name = form.hod_name.data.strip()
        dept.hod_email = (form.hod_email.data or "").strip()
        dept.hod_qualification = (form.hod_qualification.data or "").strip()
        dept.hod_message = (form.hod_message.data or "").strip()
        dept.courses_offered = (form.courses_offered.data or "").strip()
        dept.laboratories = (form.laboratories.data or "").strip()
        dept.achievements = (form.achievements.data or "").strip()
        dept.contact_email = (form.contact_email.data or "").strip()
        dept.contact_phone = (form.contact_phone.data or "").strip()
        dept.location_building = (form.location_building.data or "").strip()
        dept.student_count = form.student_count.data or 0
        dept.established_year = form.established_year.data or 2000

        db.session.commit()
        log_activity("UPDATED_DEPARTMENT", "Department", dept.id, f"Updated department {dept.name}.")
        flash("Department information updated.", "success")
        return redirect(url_for("departments.detail", slug=dept.slug))

    return render_template("departments/form.html", form=form, dept=dept)


@departments_bp.route("/<int:dept_id>/delete", methods=["POST"])
@admin_required
def delete_department(dept_id):
    dept = db.get_or_404(Department, dept_id)
    name = dept.name
    db.session.delete(dept)
    db.session.commit()
    log_activity("DELETED_DEPARTMENT", "Department", dept_id, f"Deleted department {name}.")
    flash(f"Department '{name}' removed.", "info")
    return redirect(url_for("departments.list_departments"))
