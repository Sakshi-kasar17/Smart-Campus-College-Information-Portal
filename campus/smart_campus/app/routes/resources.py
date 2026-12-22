import os
from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    send_from_directory,
    current_app,
    abort,
)
from flask_login import current_user, login_required
from sqlalchemy import or_
from app import db
from app.models import StudentResource, Department
from app.forms import ResourceForm, RESOURCE_CATEGORIES, SEMESTERS
from app.utils.helpers import (
    staff_required,
    safe_save_file,
    safe_remove_file,
    log_activity,
    create_notification,
)

resources_bp = Blueprint("resources", __name__, url_prefix="/resources")


def _dept_choices():
    depts = Department.query.order_by(Department.name.asc()).all()
    return [(0, "All Departments")] + [(d.id, f"{d.name} ({d.code})") for d in depts]


@resources_bp.route("/")
def list_resources():
    q = request.args.get("q", "").strip()
    category = request.args.get("category", "").strip()
    dept_id = request.args.get("dept", type=int)
    semester = request.args.get("semester", "").strip()

    query = StudentResource.query
    if q:
        like = f"%{q}%"
        query = query.filter(
            or_(
                StudentResource.title.ilike(like),
                StudentResource.description.ilike(like),
                StudentResource.subject_code.ilike(like),
            )
        )
    if category:
        query = query.filter_by(category=category)
    if dept_id:
        query = query.filter_by(department_id=dept_id)
    if semester and semester != "All Semesters":
        query = query.filter_by(semester=semester)

    resources = query.order_by(StudentResource.created_at.desc()).all()
    departments = Department.query.order_by(Department.name.asc()).all()
    return render_template(
        "resources/list.html",
        resources=resources,
        categories=[c[0] for c in RESOURCE_CATEGORIES],
        semesters=[s[0] for s in SEMESTERS],
        departments=departments,
        q=q,
        selected_category=category,
        selected_dept=dept_id,
        selected_semester=semester,
    )


@resources_bp.route("/<int:resource_id>/download")
def download_resource(resource_id):
    res = db.get_or_404(StudentResource, resource_id)
    res.download_count = (res.download_count or 0) + 1
    db.session.commit()

    if res.is_external:
        return redirect(res.external_url)

    folder = current_app.config["RESOURCE_UPLOAD_FOLDER"]
    fname = os.path.basename(res.file_filename or "")
    if not fname or not os.path.isfile(os.path.join(folder, fname)):
        flash("The requested file could not be found on the server.", "danger")
        return redirect(url_for("resources.list_resources"))

    return send_from_directory(
        folder,
        fname,
        as_attachment=True,
        download_name=res.file_original_name or fname,
    )


@resources_bp.route("/new", methods=["GET", "POST"])
@staff_required
def create_resource():
    form = ResourceForm()
    form.department_id.choices = _dept_choices()

    if form.validate_on_submit():
        has_file = bool(form.file.data and form.file.data.filename)
        ext_url = (form.external_url.data or "").strip()
        if not has_file and not ext_url:
            flash("Please upload a document file or provide an external educational URL.", "danger")
            return render_template("resources/form.html", form=form, resource=None)

        stored, orig, size = "", "", 0
        if has_file:
            try:
                stored, orig, size = safe_save_file(
                    form.file.data,
                    current_app.config["RESOURCE_UPLOAD_FOLDER"],
                    current_app.config["ALLOWED_DOCUMENT_EXTENSIONS"],
                )
            except ValueError as exc:
                flash(str(exc), "danger")
                return render_template("resources/form.html", form=form, resource=None)

        res = StudentResource(
            title=form.title.data.strip(),
            category=form.category.data,
            department_id=form.department_id.data if form.department_id.data else None,
            semester=form.semester.data,
            subject_code=(form.subject_code.data or "").strip().upper(),
            description=(form.description.data or "").strip(),
            file_filename=stored or "",
            file_original_name=orig or "",
            file_size=size,
            external_url=ext_url,
            uploaded_by=current_user.id,
        )
        db.session.add(res)
        db.session.commit()
        create_notification(
            f"New {res.category} Added",
            f"{res.title} is now available in the Student Resource Center.",
            notif_type="resource",
            link_url=url_for("resources.list_resources"),
        )
        log_activity("UPLOADED_RESOURCE", "Resource", res.id, f"Uploaded resource: {res.title}")
        flash("Resource uploaded successfully.", "success")
        return redirect(url_for("resources.list_resources"))

    return render_template("resources/form.html", form=form, resource=None)


@resources_bp.route("/<int:resource_id>/edit", methods=["GET", "POST"])
@login_required
def edit_resource(resource_id):
    res = db.get_or_404(StudentResource, resource_id)
    if not (current_user.is_admin or (current_user.is_faculty and res.uploaded_by == current_user.id)):
        abort(403)

    form = ResourceForm(obj=res)
    form.department_id.choices = _dept_choices()
    if request.method == "GET":
        form.department_id.data = res.department_id or 0

    if form.validate_on_submit():
        if form.file.data and form.file.data.filename:
            try:
                stored, orig, size = safe_save_file(
                    form.file.data,
                    current_app.config["RESOURCE_UPLOAD_FOLDER"],
                    current_app.config["ALLOWED_DOCUMENT_EXTENSIONS"],
                )
                if stored:
                    safe_remove_file(current_app.config["RESOURCE_UPLOAD_FOLDER"], res.file_filename)
                    res.file_filename = stored
                    res.file_original_name = orig
                    res.file_size = size
            except ValueError as exc:
                flash(str(exc), "danger")
                return render_template("resources/form.html", form=form, resource=res)

        res.title = form.title.data.strip()
        res.category = form.category.data
        res.department_id = form.department_id.data if form.department_id.data else None
        res.semester = form.semester.data
        res.subject_code = (form.subject_code.data or "").strip().upper()
        res.description = (form.description.data or "").strip()
        res.external_url = (form.external_url.data or "").strip()
        db.session.commit()
        log_activity("UPDATED_RESOURCE", "Resource", res.id, f"Updated resource: {res.title}")
        flash("Resource updated.", "success")
        return redirect(url_for("resources.list_resources"))

    return render_template("resources/form.html", form=form, resource=res)


@resources_bp.route("/<int:resource_id>/delete", methods=["POST"])
@login_required
def delete_resource(resource_id):
    res = db.get_or_404(StudentResource, resource_id)
    if not (current_user.is_admin or (current_user.is_faculty and res.uploaded_by == current_user.id)):
        abort(403)
    title = res.title
    safe_remove_file(current_app.config["RESOURCE_UPLOAD_FOLDER"], res.file_filename)
    db.session.delete(res)
    db.session.commit()
    log_activity("DELETED_RESOURCE", "Resource", resource_id, f"Deleted resource: {title}")
    flash("Resource deleted.", "info")
    return redirect(url_for("resources.list_resources"))
