import os
from datetime import datetime
from flask import Flask, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, current_user
from flask_wtf.csrf import CSRFProtect
from config import Config

db = SQLAlchemy()
login_manager = LoginManager()
csrf = CSRFProtect()

login_manager.login_view = "auth.login"
login_manager.login_message = "Please sign in to access this page."
login_manager.login_message_category = "warning"


def create_app(config_class=Config):
    """Application factory for Smart Campus portal."""
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Ensure required directories exist
    for folder in (
        app.config.get("INSTANCE_DIR"),
        app.config.get("NOTICE_UPLOAD_FOLDER"),
        app.config.get("RESOURCE_UPLOAD_FOLDER"),
        app.config.get("IMAGE_UPLOAD_FOLDER"),
    ):
        if folder:
            os.makedirs(folder, exist_ok=True)

    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)

    # Register blueprints
    from app.routes.main import main_bp
    from app.routes.auth import auth_bp
    from app.routes.departments import departments_bp
    from app.routes.notices import notices_bp
    from app.routes.calendar_routes import calendar_bp
    from app.routes.facilities import facilities_bp
    from app.routes.resources import resources_bp
    from app.routes.events import events_bp
    from app.routes.faculty import faculty_bp
    from app.routes.admin import admin_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(departments_bp)
    app.register_blueprint(notices_bp)
    app.register_blueprint(calendar_bp)
    app.register_blueprint(facilities_bp)
    app.register_blueprint(resources_bp)
    app.register_blueprint(events_bp)
    app.register_blueprint(faculty_bp)
    app.register_blueprint(admin_bp)

    # Template context processor
    @app.context_processor
    def inject_globals():
        from app.utils.helpers import get_unread_notification_count
        unread_count = 0
        if current_user.is_authenticated:
            try:
                unread_count = get_unread_notification_count(current_user)
            except Exception:
                unread_count = 0
        return {
            "portal_name": app.config["PORTAL_NAME"],
            "college_name": app.config["COLLEGE_NAME"],
            "college_short": app.config["COLLEGE_SHORT"],
            "college_tagline": app.config["COLLEGE_TAGLINE"],
            "college_address": app.config["COLLEGE_ADDRESS"],
            "college_email": app.config["COLLEGE_EMAIL"],
            "college_phone": app.config["COLLEGE_PHONE"],
            "college_est": app.config["COLLEGE_EST"],
            "college_accreditation": app.config["COLLEGE_ACCREDITATION"],
            "current_year": datetime.now().year,
            "unread_notif_count": unread_count,
        }

    # Template filters
    @app.template_filter("date_fmt")
    def date_fmt(value, fmt="%d %b %Y"):
        if not value:
            return "—"
        return value.strftime(fmt)

    @app.template_filter("time_ago")
    def time_ago(value):
        if not value:
            return ""
        diff = datetime.utcnow() - value
        seconds = int(diff.total_seconds())
        if seconds < 60:
            return "Just now"
        if seconds < 3600:
            m = seconds // 60
            return f"{m}m ago"
        if seconds < 86400:
            h = seconds // 3600
            return f"{h}h ago"
        days = seconds // 86400
        if days < 30:
            return f"{days}d ago"
        return value.strftime("%d %b %Y")

    # Custom error handlers
    @app.errorhandler(403)
    def forbidden(error):
        return render_template("errors/403.html"), 403

    @app.errorhandler(404)
    def not_found(error):
        return render_template("errors/404.html"), 404

    @app.errorhandler(413)
    def file_too_large(error):
        return render_template("errors/413.html"), 413

    @app.errorhandler(500)
    def server_error(error):
        db.session.rollback()
        return render_template("errors/500.html"), 500

    return app
