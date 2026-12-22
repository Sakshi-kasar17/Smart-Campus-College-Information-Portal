from datetime import date
from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app, abort
from flask_login import current_user, login_required
from sqlalchemy import or_
from app import db
from app.models import CollegeEvent, EventGallery, Department
from app.forms import CollegeEventForm, GalleryUploadForm, EVENT_CATEGORIES
from app.utils.helpers import staff_required, admin_required, unique_slug, safe_save_file, log_activity, create_notification

events_bp = Blueprint("events", __name__, url_prefix="/events")


@events_bp.route("/")
def list_events():
    q = request.args.get("q", "").strip()
    category = request.args.get("category", "").strip()
    tab = request.args.get("tab", "all").strip().lower()

    query = CollegeEvent.query
    if q:
        like = f"%{q}%"
        query = query.filter(or_(CollegeEvent.title.ilike(like), CollegeEvent.description.ilike(like), CollegeEvent.venue.ilike(like)))
    if category:
        query = query.filter_by(category=category)

    all_events = query.order_by(CollegeEvent.event_date.desc()).all()
    upcoming = [e for e in all_events if e.computed_status == "upcoming"]
    upcoming.sort(key=lambda e: e.event_date)
    completed = [e for e in all_events if e.computed_status == "completed"]

    return render_template(
        "events/list.html",
        upcoming=upcoming,
        completed=completed,
        categories=[c[0] for c in EVENT_CATEGORIES],
        selected_category=category,
        q=q,
        tab=tab,
    )


@events_bp.route("/gallery")
def gallery():
    category = request.args.get("category", "").strip()
    query = EventGallery.query
    if category:
        query = query.filter_by(category=category)
    photos = query.order_by(EventGallery.created_at.desc()).all()
    categories = ["Campus", "Technical", "Cultural", "Sports", "Laboratories", "Events"]
    return render_template("events/gallery.html", photos=photos, categories=categories, selected_category=category)


@events_bp.route("/gallery/upload", methods=["GET", "POST"])
@staff_required
def upload_gallery():
    form = GalleryUploadForm()
    events = CollegeEvent.query.order_by(CollegeEvent.event_date.desc()).all()
    form.event_id.choices = [(0, "General Campus Gallery")] + [(e.id, e.title) for e in events]

    if form.validate_on_submit():
        try:
            stored, _, _ = safe_save_file(
                form.image.data,
                current_app.config["IMAGE_UPLOAD_FOLDER"],
                current_app.config["ALLOWED_IMAGE_EXTENSIONS"],
            )
        except ValueError as exc:
            flash(str(exc), "danger")
            return render_template("events/gallery_form.html", form=form)

        item = EventGallery(
            title=form.title.data.strip(),
            caption=(form.caption.data or "").strip(),
            category=form.category.data,
            event_id=form.event_id.data if form.event_id.data else None,
            image_url=f"uploads/images/{stored}",
            uploaded_by=current_user.id,
        )
        db.session.add(item)
        db.session.commit()
        log_activity("UPLOADED_GALLERY", "EventGallery", item.id, f"Added photo: {item.title}")
        flash("Photograph added to campus gallery.", "success")
        return redirect(url_for("events.gallery"))

    return render_template("events/gallery_form.html", form=form)


@events_bp.route("/gallery/<int:photo_id>/delete", methods=["POST"])
@admin_required
def delete_gallery(photo_id):
    photo = db.get_or_404(EventGallery, photo_id)
    db.session.delete(photo)
    db.session.commit()
    log_activity("DELETED_GALLERY", "EventGallery", photo_id, f"Removed gallery photo: {photo.title}")
    flash("Photo removed from gallery.", "info")
    return redirect(url_for("events.gallery"))


@events_bp.route("/<slug>")
def detail(slug):
    event = CollegeEvent.query.filter_by(slug=slug).first_or_404()
    photos = event.gallery_items.order_by(EventGallery.created_at.desc()).all()
    can_manage = current_user.is_authenticated and (
        current_user.is_admin or (current_user.is_faculty and event.created_by == current_user.id)
    )
    return render_template("events/detail.html", event=event, photos=photos, can_manage=can_manage)


@events_bp.route("/new", methods=["GET", "POST"])
@staff_required
def create_event():
    form = CollegeEventForm()
    depts = Department.query.order_by(Department.name.asc()).all()
    form.department_id.choices = [(0, "College-Wide / All Departments")] + [(d.id, d.name) for d in depts]
    if request.method == "GET":
        form.event_date.data = date.today()

    if form.validate_on_submit():
        image_url = "images/event_techfest.jpg"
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
                return render_template("events/form.html", form=form, event=None)

        ev = CollegeEvent(
            title=form.title.data.strip(),
            slug=unique_slug(CollegeEvent, form.title.data),
            category=form.category.data,
            event_date=form.event_date.data,
            event_time=(form.event_time.data or "").strip(),
            venue=form.venue.data.strip(),
            organizer=(form.organizer.data or "College Committee").strip(),
            department_id=form.department_id.data if form.department_id.data else None,
            status=form.status.data,
            description=form.description.data.strip(),
            highlights=(form.highlights.data or "").strip(),
            is_featured=bool(form.is_featured.data),
            image_url=image_url,
            created_by=current_user.id,
        )
        db.session.add(ev)
        db.session.commit()
        create_notification(
            f"New {ev.category} Event",
            f"{ev.title} on {ev.event_date.strftime('%d %b %Y')} at {ev.venue}.",
            notif_type="event",
            link_url=url_for("events.detail", slug=ev.slug),
        )
        log_activity("CREATED_EVENT", "CollegeEvent", ev.id, f"Created event: {ev.title}")
        flash("Event published successfully.", "success")
        return redirect(url_for("events.detail", slug=ev.slug))

    return render_template("events/form.html", form=form, event=None)


@events_bp.route("/<int:event_id>/edit", methods=["GET", "POST"])
@login_required
def edit_event(event_id):
    ev = db.get_or_404(CollegeEvent, event_id)
    if not (current_user.is_admin or (current_user.is_faculty and ev.created_by == current_user.id)):
        abort(403)

    form = CollegeEventForm(obj=ev)
    depts = Department.query.order_by(Department.name.asc()).all()
    form.department_id.choices = [(0, "College-Wide / All Departments")] + [(d.id, d.name) for d in depts]
    if request.method == "GET":
        form.department_id.data = ev.department_id or 0

    if form.validate_on_submit():
        if form.image.data and form.image.data.filename:
            try:
                stored, _, _ = safe_save_file(
                    form.image.data,
                    current_app.config["IMAGE_UPLOAD_FOLDER"],
                    current_app.config["ALLOWED_IMAGE_EXTENSIONS"],
                )
                if stored:
                    ev.image_url = f"uploads/images/{stored}"
            except ValueError as exc:
                flash(str(exc), "danger")
                return render_template("events/form.html", form=form, event=ev)

        ev.title = form.title.data.strip()
        ev.slug = unique_slug(CollegeEvent, form.title.data, instance_id=ev.id)
        ev.category = form.category.data
        ev.event_date = form.event_date.data
        ev.event_time = (form.event_time.data or "").strip()
        ev.venue = form.venue.data.strip()
        ev.organizer = (form.organizer.data or "").strip()
        ev.department_id = form.department_id.data if form.department_id.data else None
        ev.status = form.status.data
        ev.description = form.description.data.strip()
        ev.highlights = (form.highlights.data or "").strip()
        ev.is_featured = bool(form.is_featured.data)
        db.session.commit()
        log_activity("UPDATED_EVENT", "CollegeEvent", ev.id, f"Updated event: {ev.title}")
        flash("Event updated.", "success")
        return redirect(url_for("events.detail", slug=ev.slug))

    return render_template("events/form.html", form=form, event=ev)


@events_bp.route("/<int:event_id>/delete", methods=["POST"])
@login_required
def delete_event(event_id):
    ev = db.get_or_404(CollegeEvent, event_id)
    if not (current_user.is_admin or (current_user.is_faculty and ev.created_by == current_user.id)):
        abort(403)
    title = ev.title
    db.session.delete(ev)
    db.session.commit()
    log_activity("DELETED_EVENT", "CollegeEvent", event_id, f"Deleted event: {title}")
    flash("Event deleted.", "info")
    return redirect(url_for("events.list_events"))
