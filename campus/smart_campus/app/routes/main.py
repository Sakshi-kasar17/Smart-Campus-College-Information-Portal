from datetime import date
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from sqlalchemy import or_
from app import db
from app.models import (
    Department,
    Faculty,
    Notice,
    AcademicEvent,
    Facility,
    StudentResource,
    CollegeEvent,
    EventGallery,
    Notification,
    NotificationRead,
)

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    today = date.today()
    important_notices = (
        Notice.query.filter_by(is_important=True)
        .order_by(Notice.publish_date.desc())
        .limit(4)
        .all()
    )
    latest_notices = (
        Notice.query.order_by(Notice.is_important.desc(), Notice.publish_date.desc())
        .limit(6)
        .all()
    )
    upcoming_events = (
        CollegeEvent.query.filter(CollegeEvent.event_date >= today)
        .order_by(CollegeEvent.event_date.asc())
        .limit(3)
        .all()
    )
    if len(upcoming_events) < 3:
        upcoming_events = (
            CollegeEvent.query.order_by(CollegeEvent.is_featured.desc(), CollegeEvent.event_date.desc())
            .limit(3)
            .all()
        )
    calendar_highlights = (
        AcademicEvent.query.filter(AcademicEvent.start_date >= today)
        .order_by(AcademicEvent.start_date.asc())
        .limit(5)
        .all()
    )
    departments = Department.query.order_by(Department.name.asc()).all()
    facilities = Facility.query.order_by(Facility.id.asc()).limit(6).all()
    resources = StudentResource.query.order_by(StudentResource.download_count.desc()).limit(4).all()
    achievements = (
        CollegeEvent.query.filter(CollegeEvent.category.in_(["Achievement", "Technical", "Celebration"]))
        .order_by(CollegeEvent.event_date.desc())
        .limit(3)
        .all()
    )
    gallery_preview = EventGallery.query.order_by(EventGallery.created_at.desc()).limit(6).all()

    stats = {
        "departments": Department.query.count(),
        "faculty": Faculty.query.count(),
        "students": sum(d.student_count or 0 for d in departments),
        "resources": StudentResource.query.count(),
        "notices": Notice.query.count(),
        "facilities": Facility.query.count(),
    }

    return render_template(
        "index.html",
        important_notices=important_notices,
        latest_notices=latest_notices,
        upcoming_events=upcoming_events,
        calendar_highlights=calendar_highlights,
        departments=departments,
        facilities=facilities,
        resources=resources,
        achievements=achievements,
        gallery_preview=gallery_preview,
        stats=stats,
    )


@main_bp.route("/search")
def search():
    q = request.args.get("q", "").strip()
    scope = request.args.get("scope", "all").strip().lower()

    results = {
        "departments": [],
        "notices": [],
        "faculty": [],
        "events": [],
        "facilities": [],
        "resources": [],
    }

    if q:
        like = f"%{q}%"
        if scope in ("all", "departments"):
            results["departments"] = Department.query.filter(
                or_(
                    Department.name.ilike(like),
                    Department.code.ilike(like),
                    Department.short_desc.ilike(like),
                    Department.description.ilike(like),
                    Department.courses_offered.ilike(like),
                )
            ).all()
        if scope in ("all", "notices"):
            results["notices"] = Notice.query.filter(
                or_(
                    Notice.title.ilike(like),
                    Notice.content.ilike(like),
                    Notice.category.ilike(like),
                )
            ).order_by(Notice.publish_date.desc()).all()
        if scope in ("all", "faculty"):
            results["faculty"] = Faculty.query.filter(
                or_(
                    Faculty.name.ilike(like),
                    Faculty.designation.ilike(like),
                    Faculty.specialization.ilike(like),
                    Faculty.qualification.ilike(like),
                )
            ).all()
        if scope in ("all", "events"):
            results["events"] = CollegeEvent.query.filter(
                or_(
                    CollegeEvent.title.ilike(like),
                    CollegeEvent.description.ilike(like),
                    CollegeEvent.category.ilike(like),
                    CollegeEvent.venue.ilike(like),
                )
            ).order_by(CollegeEvent.event_date.desc()).all()
        if scope in ("all", "facilities"):
            results["facilities"] = Facility.query.filter(
                or_(
                    Facility.name.ilike(like),
                    Facility.category.ilike(like),
                    Facility.short_desc.ilike(like),
                    Facility.description.ilike(like),
                    Facility.amenities.ilike(like),
                )
            ).all()
        if scope in ("all", "resources"):
            results["resources"] = StudentResource.query.filter(
                or_(
                    StudentResource.title.ilike(like),
                    StudentResource.description.ilike(like),
                    StudentResource.category.ilike(like),
                    StudentResource.subject_code.ilike(like),
                )
            ).all()

    total_count = sum(len(v) for v in results.values())
    return render_template(
        "search.html",
        q=q,
        scope=scope,
        results=results,
        total_count=total_count,
    )


@main_bp.route("/notifications")
@login_required
def notifications():
    items = (
        Notification.query.filter(
            or_(Notification.user_id.is_(None), Notification.user_id == current_user.id)
        )
        .order_by(Notification.created_at.desc())
        .all()
    )
    read_ids = {
        r.notification_id for r in NotificationRead.query.filter_by(user_id=current_user.id).all()
    }
    enriched = []
    for n in items:
        is_read = n.is_read if n.user_id == current_user.id else (n.id in read_ids)
        enriched.append({"notif": n, "is_read": is_read})
    return render_template("notifications.html", notifications=enriched)


@main_bp.route("/notifications/<int:notif_id>/read", methods=["POST"])
@login_required
def mark_notification_read(notif_id):
    notif = db.get_or_404(Notification, notif_id)
    if notif.user_id == current_user.id:
        notif.is_read = True
        db.session.commit()
    elif notif.user_id is None:
        exists = NotificationRead.query.filter_by(notification_id=notif.id, user_id=current_user.id).first()
        if not exists:
            db.session.add(NotificationRead(notification_id=notif.id, user_id=current_user.id))
            db.session.commit()
    if notif.link_url and notif.link_url.startswith("/"):
        return redirect(notif.link_url)
    return redirect(url_for("main.notifications"))


@main_bp.route("/notifications/read-all", methods=["POST"])
@login_required
def mark_all_notifications_read():
    broadcasts = Notification.query.filter(Notification.user_id.is_(None)).all()
    existing_ids = {
        r.notification_id for r in NotificationRead.query.filter_by(user_id=current_user.id).all()
    }
    for n in broadcasts:
        if n.id not in existing_ids:
            db.session.add(NotificationRead(notification_id=n.id, user_id=current_user.id))
    Notification.query.filter_by(user_id=current_user.id, is_read=False).update({"is_read": True})
    db.session.commit()
    flash("All notifications marked as read.", "success")
    return redirect(url_for("main.notifications"))


@main_bp.route("/contact")
def contact():
    departments = Department.query.order_by(Department.name.asc()).all()
    return render_template("contact.html", departments=departments)
