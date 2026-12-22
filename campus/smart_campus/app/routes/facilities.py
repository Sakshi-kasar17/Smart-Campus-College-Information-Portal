from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from app import db
from app.models import Facility
from app.forms import FacilityForm, FACILITY_CATEGORIES
from app.utils.helpers import admin_required, unique_slug, safe_save_file, log_activity

facilities_bp = Blueprint("facilities", __name__, url_prefix="/facilities")


@facilities_bp.route("/")
def list_facilities():
    category = request.args.get("category", "").strip()
    query = Facility.query
    if category:
        query = query.filter_by(category=category)
    facilities = query.order_by(Facility.id.asc()).all()
    return render_template(
        "facilities/list.html",
        facilities=facilities,
        categories=[c[0] for c in FACILITY_CATEGORIES],
        selected_category=category,
    )


@facilities_bp.route("/<slug>")
def detail(slug):
    facility = Facility.query.filter_by(slug=slug).first_or_404()
    others = Facility.query.filter(Facility.id != facility.id).limit(4).all()
    return render_template("facilities/detail.html", facility=facility, others=others)


@facilities_bp.route("/new", methods=["GET", "POST"])
@admin_required
def create_facility():
    form = FacilityForm()
    if form.validate_on_submit():
        image_url = "images/hero_campus.jpg"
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
                return render_template("facilities/form.html", form=form, facility=None)

        facility = Facility(
            name=form.name.data.strip(),
            slug=unique_slug(Facility, form.name.data),
            category=form.category.data,
            short_desc=form.short_desc.data.strip(),
            description=form.description.data.strip(),
            amenities=(form.amenities.data or "").strip(),
            operating_hours=(form.operating_hours.data or "").strip(),
            location=(form.location.data or "").strip(),
            capacity=(form.capacity.data or "").strip(),
            contact_person=(form.contact_person.data or "").strip(),
            image_url=image_url,
        )
        db.session.add(facility)
        db.session.commit()
        log_activity("ADDED_FACILITY", "Facility", facility.id, f"Added facility: {facility.name}")
        flash(f"Facility '{facility.name}' added.", "success")
        return redirect(url_for("facilities.detail", slug=facility.slug))

    return render_template("facilities/form.html", form=form, facility=None)


@facilities_bp.route("/<int:facility_id>/edit", methods=["GET", "POST"])
@admin_required
def edit_facility(facility_id):
    facility = db.get_or_404(Facility, facility_id)
    form = FacilityForm(obj=facility)
    if form.validate_on_submit():
        if form.image.data and form.image.data.filename:
            try:
                stored, _, _ = safe_save_file(
                    form.image.data,
                    current_app.config["IMAGE_UPLOAD_FOLDER"],
                    current_app.config["ALLOWED_IMAGE_EXTENSIONS"],
                )
                if stored:
                    facility.image_url = f"uploads/images/{stored}"
            except ValueError as exc:
                flash(str(exc), "danger")
                return render_template("facilities/form.html", form=form, facility=facility)

        facility.name = form.name.data.strip()
        facility.slug = unique_slug(Facility, form.name.data, instance_id=facility.id)
        facility.category = form.category.data
        facility.short_desc = form.short_desc.data.strip()
        facility.description = form.description.data.strip()
        facility.amenities = (form.amenities.data or "").strip()
        facility.operating_hours = (form.operating_hours.data or "").strip()
        facility.location = (form.location.data or "").strip()
        facility.capacity = (form.capacity.data or "").strip()
        facility.contact_person = (form.contact_person.data or "").strip()
        db.session.commit()
        log_activity("UPDATED_FACILITY", "Facility", facility.id, f"Updated facility: {facility.name}")
        flash("Facility details updated.", "success")
        return redirect(url_for("facilities.detail", slug=facility.slug))

    return render_template("facilities/form.html", form=form, facility=facility)


@facilities_bp.route("/<int:facility_id>/delete", methods=["POST"])
@admin_required
def delete_facility(facility_id):
    facility = db.get_or_404(Facility, facility_id)
    name = facility.name
    db.session.delete(facility)
    db.session.commit()
    log_activity("DELETED_FACILITY", "Facility", facility_id, f"Deleted facility: {name}")
    flash(f"Facility '{name}' removed.", "info")
    return redirect(url_for("facilities.list_facilities"))
