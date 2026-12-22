import os
from datetime import date
from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    send_file,
    send_from_directory,
    current_app,
    abort,
)
from flask_login import current_user, login_required
from sqlalchemy import or_
from app import db
from app.models import Notice, Department
from app.forms import NoticeForm, NOTICE_CATEGORIES
from app.utils.helpers import (
    staff_required,
    unique_slug,
    safe_save_file,
    safe_remove_file,
    log_activity,
    create_notification,
)
from app.utils.pdf_generator import generate_notice_pdf

notices_bp = Blueprint("notices", __name__, url_prefix="/notices")


def _populate_dept_choices(form):
    depts = Department.query.order_by(Department.name.asc()).all()
    if current_user.is_faculty and not current_user.is_admin and current_user.department_id:
        own = [d for d in depts if d.id == current_user.department_id]
        form.department_id.choices = [(d.id, f"{d.name} ({d.code})") for d in own]
    else:
        form.department_id.choices = [(0, "All Departments (College-Wide)")] + [
            (d.id, f"{d.name} ({d.code})") for d in depts
        ]


@notices_bp.route("/")
def list_notices():
    q = request.args.get("q", "").strip()
    category = request.args.get("category", "").strip()
    dept_id = request.args.get("dept", type=int)
    important_only = request.args.get("important") == "1"

    query = Notice.query
    if q:
        like = f"%{q}%"
        query = query.filter(or_(Notice.title.ilike(like), Notice.content.ilike(like)))
    if category:
        query = query.filter(Notice.category == category)
    if dept_id:
        query = query.filter(Notice.department_id == dept_id)
    if important_only:
        query = query.filter(Notice.is_important.is_(True))

    notices = query.order_by(Notice.is_important.desc(), Notice.publish_date.desc()).all()
    departments = Department.query.order_by(Department.name.asc()).all()
    return render_template(
        "notices/list.html",
        notices=notices,
        categories=[c[0] for c in NOTICE_CATEGORIES],
        departments=departments,
        q=q,
        selected_category=category,
        selected_dept=dept_id,
        important_only=important_only,
    )


@notices_bp.route("/<slug>")
def detail(slug):
    notice = Notice.query.filter_by(slug=slug).first_or_404()
    notice.views_count = (notice.views_count or 0) + 1
    db.session.commit()
    related = (
        Notice.query.filter(Notice.id != notice.id, Notice.category == notice.category)
        .order_by(Notice.publish_date.desc())
        .limit(4)
        .all()
    )
    can_manage = current_user.is_authenticated and (
        current_user.is_admin or (current_user.is_faculty and notice.author_id == current_user.id)
    )
    return render_template("notices/detail.html", notice=notice, related=related, can_manage=can_manage)


@notices_bp.route("/<int:notice_id>/pdf")
def export_pdf(notice_id):
    notice = db.get_or_404(Notice, notice_id)
    pdf_buffer = generate_notice_pdf(notice, current_app.config["COLLEGE_NAME"])
    return send_file(
        pdf_buffer,
        as_attachment=True,
        download_name=f"{notice.slug}.pdf",
        mimetype="application/pdf",
    )


@notices_bp.route("/<int:notice_id>/attachment")
def download_attachment(notice_id):
    notice = db.get_or_404(Notice, notice_id)
    if not notice.attachment_filename:
        abort(404)
    folder = current_app.config["NOTICE_UPLOAD_FOLDER"]
    fname = os.path.basename(notice.attachment_filename)
    if not os.path.isfile(os.path.join(folder, fname)):
        abort(404)
    return send_from_directory(
        folder,
        fname,
        as_attachment=True,
        download_name=notice.attachment_original_name or fname,
    )


@notices_bp.route("/new", methods=["GET", "POST"])
@staff_required
def create_notice():
    form = NoticeForm()
    _populate_dept_choices(form)
    if request.method == "GET":
        form.publish_date.data = date.today()
        if current_user.is_faculty and not current_user.is_admin:
            form.category.data = "Department"

    if form.validate_on_submit():
        stored_name, orig_name = "", ""
        if form.attachment.data and form.attachment.data.filename:
            try:
                stored_name, orig_name, _ = safe_save_file(
                    form.attachment.data,
                    current_app.config["NOTICE_UPLOAD_FOLDER"],
                    current_app.config["ALLOWED_PDF_EXTENSIONS"],
                )
            except ValueError as exc:
                flash(str(exc), "danger")
                return render_template("notices/form.html", form=form, notice=None)

        dept_id = form.department_id.data if form.department_id.data else None
        if current_user.is_faculty and not current_user.is_admin and current_user.department_id:
            dept_id = current_user.department_id

        notice = Notice(
            title=form.title.data.strip(),
            slug=unique_slug(Notice, form.title.data),
            content=form.content.data.strip(),
            category=form.category.data,
            department_id=dept_id,
            author_id=current_user.id,
            attachment_filename=stored_name or "",
            attachment_original_name=orig_name or "",
            publish_date=form.publish_date.data,
            expiry_date=form.expiry_date.data,
            is_important=bool(form.is_important.data),
        )
        db.session.add(notice)
        db.session.commit()

        notif_type = "exam" if notice.category == "Examination" else "notice"
        create_notification(
            f"New {notice.category} Notice",
            notice.title,
            notif_type=notif_type,
            link_url=url_for("notices.detail", slug=notice.slug),
        )
        log_activity("PUBLISHED_NOTICE", "Notice", notice.id, f"Published notice: {notice.title}")
        flash("Notice published and broadcast to Smart Campus.", "success")
        return redirect(url_for("notices.detail", slug=notice.slug))

    return render_template("notices/form.html", form=form, notice=None)


@notices_bp.route("/<int:notice_id>/edit", methods=["GET", "POST"])
@login_required
def edit_notice(notice_id):
    notice = db.get_or_404(Notice, notice_id)
    if not (current_user.is_admin or (current_user.is_faculty and notice.author_id == current_user.id)):
        abort(403)

    form = NoticeForm(obj=notice)
    _populate_dept_choices(form)
    if request.method == "GET":
        form.department_id.data = notice.department_id or 0

    if form.validate_on_submit():
        if form.attachment.data and form.attachment.data.filename:
            try:
                stored_name, orig_name, _ = safe_save_file(
                    form.attachment.data,
                    current_app.config["NOTICE_UPLOAD_FOLDER"],
                    current_app.config["ALLOWED_PDF_EXTENSIONS"],
                )
                if stored_name:
                    safe_remove_file(current_app.config["NOTICE_UPLOAD_FOLDER"], notice.attachment_filename)
                    notice.attachment_filename = stored_name
                    notice.attachment_original_name = orig_name
            except ValueError as exc:
                flash(str(exc), "danger")
                return render_template("notices/form.html", form=form, notice=notice)

        notice.title = form.title.data.strip()
        notice.slug = unique_slug(Notice, form.title.data, instance_id=notice.id)
        notice.category = form.category.data
        notice.content = form.content.data.strip()
        notice.publish_date = form.publish_date.data
        notice.expiry_date = form.expiry_date.data
        notice.is_important = bool(form.is_important.data)
        if current_user.is_admin:
            notice.department_id = form.department_id.data if form.department_id.data else None

        db.session.commit()
        log_activity("UPDATED_NOTICE", "Notice", notice.id, f"Updated notice: {notice.title}")
        flash("Notice updated successfully.", "success")
        return redirect(url_for("notices.detail", slug=notice.slug))

    return render_template("notices/form.html", form=form, notice=notice)


@notices_bp.route("/<int:notice_id>/delete", methods=["POST"])
@login_required
def delete_notice(notice_id):
    notice = db.get_or_404(Notice, notice_id)
    if not (current_user.is_admin or (current_user.is_faculty and notice.author_id == current_user.id)):
        abort(403)
    title = notice.title
    safe_remove_file(current_app.config["NOTICE_UPLOAD_FOLDER"], notice.attachment_filename)
    db.session.delete(notice)
    db.session.commit()
    log_activity("DELETED_NOTICE", "Notice", notice_id, f"Deleted notice: {title}")
    flash("Notice deleted.", "info")
    return redirect(url_for("notices.list_notices"))
