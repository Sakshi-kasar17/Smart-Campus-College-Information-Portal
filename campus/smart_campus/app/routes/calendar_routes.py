from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, send_file, current_app
from app import db
from app.models import AcademicEvent, Department
from app.forms import AcademicEventForm, CALENDAR_TYPES
from app.utils.helpers import admin_required, staff_required, log_activity, create_notification
from app.utils.pdf_generator import generate_calendar_pdf

calendar_bp = Blueprint("calendar", __name__, url_prefix="/calendar")


@calendar_bp.route("/")
def view_calendar():
    event_type = request.args.get("type", "").strip()
    query = AcademicEvent.query
    if event_type:
        query = query.filter_by(event_type=event_type)
    events = query.order_by(AcademicEvent.start_date.asc()).all()
    return render_template(
        "calendar/index.html",
        events=events,
        event_types=[t[0] for t in CALENDAR_TYPES],
        type_colors=AcademicEvent.TYPE_COLORS,
        selected_type=event_type,
    )


@calendar_bp.route("/api/events")
def api_events():
    event_type = request.args.get("type", "").strip()
    query = AcademicEvent.query
    if event_type:
        query = query.filter_by(event_type=event_type)
    events = query.order_by(AcademicEvent.start_date.asc()).all()
    return jsonify([e.to_dict() for e in events])


@calendar_bp.route("/export-pdf")
def export_pdf():
    events = AcademicEvent.query.order_by(AcademicEvent.start_date.asc()).all()
    pdf_buffer = generate_calendar_pdf(events, "Academic Year 2026–27", current_app.config["COLLEGE_NAME"])
    return send_file(
        pdf_buffer,
        as_attachment=True,
        download_name="smart_campus_academic_calendar_2026_27.pdf",
        mimetype="application/pdf",
    )


@calendar_bp.route("/new", methods=["GET", "POST"])
@staff_required
def create_event():
    form = AcademicEventForm()
    depts = Department.query.order_by(Department.name.asc()).all()
    form.department_id.choices = [(0, "All Departments")] + [(d.id, d.name) for d in depts]
    if request.method == "GET":
        form.academic_term.data = "2026–27 Semester I"

    if form.validate_on_submit():
        ev = AcademicEvent(
            title=form.title.data.strip(),
            event_type=form.event_type.data,
            academic_term=form.academic_term.data.strip(),
            department_id=form.department_id.data if form.department_id.data else None,
            start_date=form.start_date.data,
            end_date=form.end_date.data,
            description=(form.description.data or "").strip(),
            color=AcademicEvent.TYPE_COLORS.get(form.event_type.data, "#1d4ed8"),
        )
        db.session.add(ev)
        db.session.commit()
        create_notification(
            f"Calendar Updated: {ev.event_type}",
            f"{ev.title} scheduled for {ev.start_date.strftime('%d %b %Y')}.",
            notif_type="calendar",
            link_url=url_for("calendar.view_calendar"),
        )
        log_activity("ADDED_CALENDAR_EVENT", "AcademicEvent", ev.id, f"Added calendar entry: {ev.title}")
        flash("Academic calendar event saved.", "success")
        return redirect(url_for("calendar.view_calendar"))

    return render_template("calendar/form.html", form=form, event=None)


@calendar_bp.route("/<int:event_id>/edit", methods=["GET", "POST"])
@admin_required
def edit_event(event_id):
    ev = db.get_or_404(AcademicEvent, event_id)
    form = AcademicEventForm(obj=ev)
    depts = Department.query.order_by(Department.name.asc()).all()
    form.department_id.choices = [(0, "All Departments")] + [(d.id, d.name) for d in depts]
    if request.method == "GET":
        form.department_id.data = ev.department_id or 0

    if form.validate_on_submit():
        ev.title = form.title.data.strip()
        ev.event_type = form.event_type.data
        ev.academic_term = form.academic_term.data.strip()
        ev.department_id = form.department_id.data if form.department_id.data else None
        ev.start_date = form.start_date.data
        ev.end_date = form.end_date.data
        ev.description = (form.description.data or "").strip()
        ev.color = AcademicEvent.TYPE_COLORS.get(ev.event_type, "#1d4ed8")
        db.session.commit()
        log_activity("UPDATED_CALENDAR_EVENT", "AcademicEvent", ev.id, f"Updated calendar entry: {ev.title}")
        flash("Academic calendar event updated.", "success")
        return redirect(url_for("calendar.view_calendar"))

    return render_template("calendar/form.html", form=form, event=ev)


@calendar_bp.route("/<int:event_id>/delete", methods=["POST"])
@admin_required
def delete_event(event_id):
    ev = db.get_or_404(AcademicEvent, event_id)
    title = ev.title
    db.session.delete(ev)
    db.session.commit()
    log_activity("DELETED_CALENDAR_EVENT", "AcademicEvent", event_id, f"Deleted calendar entry: {title}")
    flash("Calendar event removed.", "info")
    return redirect(url_for("calendar.view_calendar"))
