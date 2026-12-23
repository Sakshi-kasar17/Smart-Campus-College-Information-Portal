import os
from datetime import timedelta
from dotenv import load_dotenv

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))


class Config:
    """Base application configuration."""

    SECRET_KEY = os.environ.get("SECRET_KEY", "smart-campus-dev-key-crestview-2026-change-in-prod")
    PORTAL_NAME = os.environ.get("PORTAL_NAME", "Smart Campus")
    COLLEGE_NAME = os.environ.get("COLLEGE_NAME", "Crestview College of Science & Technology")
    COLLEGE_SHORT = "CCST"
    COLLEGE_TAGLINE = "Empowering Minds Through Knowledge, Innovation & Integrity"
    COLLEGE_ADDRESS = "42 University Avenue, Knowledge Park, Pune – 411004, Maharashtra"
    COLLEGE_EMAIL = "info@crestview.edu"
    COLLEGE_PHONE = "+91 20 2560 4400"
    COLLEGE_WEBSITE = "www.crestview.edu"
    COLLEGE_EST = "1998"
    COLLEGE_ACCREDITATION = "NAAC 'A+' Accredited"

    # Database
    INSTANCE_DIR = os.path.join(BASE_DIR, "instance")
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL",
        f"sqlite:///{os.path.join(INSTANCE_DIR, 'smart_campus.db')}",
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Session & Cookies
    REMEMBER_COOKIE_DURATION = timedelta(days=7)
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    WTF_CSRF_ENABLED = True
    WTF_CSRF_TIME_LIMIT = 3600

   # File uploads - Vercel compatible temporary storage
UPLOAD_FOLDER = os.path.join("/tmp", "smart_campus_uploads")
NOTICE_UPLOAD_FOLDER = os.path.join(UPLOAD_FOLDER, "notices")
RESOURCE_UPLOAD_FOLDER = os.path.join(UPLOAD_FOLDER, "resources")
IMAGE_UPLOAD_FOLDER = os.path.join(UPLOAD_FOLDER, "images")
    MAX_CONTENT_LENGTH = int(os.environ.get("MAX_CONTENT_LENGTH", 10 * 1024 * 1024))  # 10 MB

    ALLOWED_DOCUMENT_EXTENSIONS = {"pdf", "doc", "docx", "ppt", "pptx", "xls", "xlsx", "txt", "zip"}
    ALLOWED_PDF_EXTENSIONS = {"pdf"}
    ALLOWED_IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "webp", "gif"}


class TestingConfig(Config):
    """Testing configuration using an in-memory SQLite database."""

    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    WTF_CSRF_ENABLED = False
    SERVER_NAME = "localhost"
