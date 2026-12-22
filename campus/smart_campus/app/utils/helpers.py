import os
import re
import uuid
from functools import wraps
from flask import abort, flash, redirect, request, url_for
from flask_login import current_user
from werkzeug.utils import secure_filename
from app import db
from app.models import ActivityLog, Notification, NotificationRead


def admin_required(view):
    """Allow access only to authenticated administrators."""
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not current_user.is_authenticated:
            flash("Please sign in to access this page.", "warning")
            return redirect(url_for("auth.login", next=request.url))
        if not current_user.is_admin:
            abort(403)
        return view(*args, **kwargs)
    return wrapped


def staff_required(view):
    """Allow access to authenticated administrators and faculty."""
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not current_user.is_authenticated:
            flash("Please sign in to access this page.", "warning")
            return redirect(url_for("auth.login", next=request.url))
        if not current_user.is_staff:
            abort(403)
        return view(*args, **kwargs)
    return wrapped


def slugify(text: str, max_length: int = 120) -> str:
    """Create a URL-safe slug from text."""
    text = (text or "").lower().strip()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[\s_-]+", "-", text)
    text = text.strip("-")
    return (text[:max_length] or "item")


def unique_slug(model, text: str, instance_id: int = None) -> str:
    """Ensure slug uniqueness for a given SQLAlchemy model."""
    base = slugify(text)
    slug = base
    counter = 1
    while True:
        existing = model.query.filter_by(slug=slug).first()
        if not existing or (instance_id and existing.id == instance_id):
            return slug
        counter += 1
        slug = f"{base}-{counter}"


def allowed_file(filename: str, allowed_extensions: set) -> bool:
    return bool(filename and "." in filename and filename.rsplit(".", 1)[1].lower() in allowed_extensions)


def safe_save_file(file_storage, destination_folder: str, allowed_extensions: set):
    """
    Validate and save an uploaded file using a UUID prefix to avoid collisions
    and path traversal. Returns (stored_filename, original_name, file_size) or (None, None, 0).
    """
    if not file_storage or not file_storage.filename:
        return None, None, 0

    original = secure_filename(file_storage.filename)
    if not original or not allowed_file(original, allowed_extensions):
        raise ValueError(
            f"Unsupported file type. Allowed formats: {', '.join(sorted(allowed_extensions)).upper()}."
        )

    ext = original.rsplit(".", 1)[1].lower()
    stored_name = f"{uuid.uuid4().hex}.{ext}"
    os.makedirs(destination_folder, exist_ok=True)
    full_path = os.path.join(destination_folder, stored_name)
    file_storage.save(full_path)
    file_size = os.path.getsize(full_path)
    return stored_name, original, file_size


def safe_remove_file(folder: str, filename: str) -> None:
    """Safely delete an uploaded file if it exists inside folder."""
    if not filename:
        return
    clean_name = os.path.basename(filename)
    path = os.path.join(folder, clean_name)
    if os.path.isfile(path):
        try:
            os.remove(path)
        except OSError:
            pass


def log_activity(action: str, entity_type: str = "", entity_id: int = None, details: str = "") -> None:
    """Write an audit entry to activity_logs."""
    try:
        user_id = current_user.id if current_user and current_user.is_authenticated else None
        ip = request.remote_addr if request else "system"
        entry = ActivityLog(
            user_id=user_id,
            action=action[:80],
            entity_type=entity_type[:50],
            entity_id=entity_id,
            details=details[:360],
            ip_address=(ip or "")[:64],
        )
        db.session.add(entry)
        db.session.commit()
    except Exception:
        db.session.rollback()


def create_notification(title: str, message: str, notif_type: str = "announcement",
                        link_url: str = "", user_id: int = None) -> Notification:
    """Create a broadcast or user-specific notification."""
    notif = Notification(
        title=title[:180],
        message=message,
        notif_type=notif_type[:40],
        link_url=link_url[:300],
        user_id=user_id,
    )
    db.session.add(notif)
    db.session.commit()
    return notif


def get_unread_notification_count(user) -> int:
    """Return unread notification count accurately for the given user."""
    if not user or not user.is_authenticated:
        return 0
    read_ids = {
        r.notification_id
        for r in NotificationRead.query.filter_by(user_id=user.id).all()
    }
    broadcast_unread = Notification.query.filter(
        Notification.user_id.is_(None),
        ~Notification.id.in_(read_ids) if read_ids else True,
    ).count()
    direct_unread = Notification.query.filter_by(user_id=user.id, is_read=False).count()
    return broadcast_unread + direct_unread


def safe_redirect_target(target: str, fallback: str) -> str:
    """Prevent open redirects on login next parameter."""
    if target and target.startswith("/") and not target.startswith("//"):
        return target
    return fallback
