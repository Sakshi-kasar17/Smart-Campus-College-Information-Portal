from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from sqlalchemy import or_
from app import db
from app.models import Faculty, Department
from app.forms import FacultyForm
from app.utils.helpers import admin_required, safe_save_file, log_activity

faculty_bp = Blueprint("faculty", __name__, url_prefix="/faculty")


@faculty_bp.route("/")
def list_faculty():
    q = request.args.get("q", "").strip()
    dept_id = request.args.get("dept", type=int)

    query = Faculty.query
    if q:
        like = f"%{q}%"
        query = query.filter(
            or_(
                Faculty.name.ilike(like),
                Faculty.designation.ilike(like),
                Faculty.specialization.ilike(like),
                Faculty.qualification.ilike(like),
            )
        )
    if dept_id:
        query = query.filter_by(department_id=dept_id)

    members = query.order_by(Faculty.is_hod.desc(), Faculty.name.asc()).all()
    departments = Department.query.order_by(Department.name.asc()).all()
    return render_template(
        "faculty/list.html",
        members=members,
        departments=departments,
        q=q,
        selected_dept=dept_id,
    )


@faculty_bp.route("/new", methods=["GET", "POST"])
@admin_required
def create_faculty():
    form = FacultyForm()
    depts = Department.query.order_by(Department.name.asc()).all()
    form.department_id.choices = [(d.id, d.name) for d in depts]

    if form.validate_on_submit():
        image_url = ""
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
                return render_template("faculty/form.html", form=form, member=None)

        member = Faculty(
            name=form.name.data.strip(),
            designation=form.designation.data.strip(),
            department_id=form.department_id.data,
            qualification=form.qualification.data.strip(),
            specialization=(form.specialization.data or "").strip(),
            experience_years=form.experience_years.data or 0,
            email=form.email.data.strip().lower(),
            phone=(form.phone.data or "").strip(),
            office_room=(form.office_room.data or "").strip(),
            bio=(form.bio.data or "").strip(),
            is_hod=bool(form.is_hod.data),
            image_url=image_url,
        )
        db.session.add(member)
        db.session.commit()
        log_activity("ADDED_FACULTY", "Faculty", member.id, f"Added faculty profile: {member.name}")
        flash(f"Faculty member '{member.name}' added.", "success")
        return redirect(url_for("faculty.list_faculty"))

    return render_template("faculty/form.html", form=form, member=None)


@faculty_bp.route("/<int:faculty_id>/edit", methods=["GET", "POST"])
@admin_required
def edit_faculty(faculty_id):
    member = db.get_or_404(Faculty, faculty_id)
    form = FacultyForm(obj=member)
    depts = Department.query.order_by(Department.name.asc()).all()
    form.department_id.choices = [(d.id, d.name) for d in depts]

    if form.validate_on_submit():
        if form.image.data and form.image.data.filename:
            try:
                stored, _, _ = safe_save_file(
                    form.image.data,
                    current_app.config["IMAGE_UPLOAD_FOLDER"],
                    current_app.config["ALLOWED_IMAGE_EXTENSIONS"],
                )
                if stored:
                    member.image_url = f"uploads/images/{stored}"
            except ValueError as exc:
                flash(str(exc), "danger")
                return render_template("faculty/form.html", form=form, member=member)

        member.name = form.name.data.strip()
        member.designation = form.designation.data.strip()
        member.department_id = form.department_id.data
        member.qualification = form.qualification.data.strip()
        member.specialization = (form.specialization.data or "").strip()
        member.experience_years = form.experience_years.data or 0
        member.email = form.email.data.strip().lower()
        member.phone = (form.phone.data or "").strip()
        member.office_room = (form.office_room.data or "").strip()
        member.bio = (form.bio.data or "").strip()
        member.is_hod = bool(form.is_hod.data)
        db.session.commit()
        log_activity("UPDATED_FACULTY", "Faculty", member.id, f"Updated faculty profile: {member.name}")
        flash("Faculty profile updated.", "success")
        return redirect(url_for("faculty.list_faculty"))

    return render_template("faculty/form.html", form=form, member=member)


@faculty_bp.route("/<int:faculty_id>/delete", methods=["POST"])
@admin_required
def delete_faculty(faculty_id):
    member = db.get_or_404(Faculty, faculty_id)
    name = member.name
    db.session.delete(member)
    db.session.commit()
    log_activity("DELETED_FACULTY", "Faculty", faculty_id, f"Deleted faculty profile: {name}")
    flash(f"Faculty profile '{name}' removed.", "info")
    return redirect(url_for("faculty.list_faculty"))
