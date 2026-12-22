from datetime import datetime, date
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app import db, login_manager


class Department(db.Model):
    __tablename__ = "departments"

    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(16), unique=True, nullable=False, index=True)
    name = db.Column(db.String(120), unique=True, nullable=False)
    slug = db.Column(db.String(140), unique=True, nullable=False, index=True)
    short_desc = db.Column(db.String(260), nullable=False)
    description = db.Column(db.Text, nullable=False)
    vision = db.Column(db.Text, default="")
    mission = db.Column(db.Text, default="")
    hod_name = db.Column(db.String(120), nullable=False)
    hod_email = db.Column(db.String(120), default="")
    hod_qualification = db.Column(db.String(160), default="")
    hod_message = db.Column(db.Text, default="")
    courses_offered = db.Column(db.Text, default="")
    laboratories = db.Column(db.Text, default="")
    achievements = db.Column(db.Text, default="")
    image_url = db.Column(db.String(300), default="images/dept_cs.jpg")
    contact_email = db.Column(db.String(120), default="")
    contact_phone = db.Column(db.String(40), default="")
    location_building = db.Column(db.String(120), default="")
    student_count = db.Column(db.Integer, default=0)
    established_year = db.Column(db.Integer, default=2000)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    faculty_members = db.relationship("Faculty", backref="department", lazy="dynamic", cascade="all, delete-orphan")
    notices = db.relationship("Notice", backref="department", lazy="dynamic")
    resources = db.relationship("StudentResource", backref="department", lazy="dynamic")
    academic_events = db.relationship("AcademicEvent", backref="department", lazy="dynamic")
    college_events = db.relationship("CollegeEvent", backref="department", lazy="dynamic")
    users = db.relationship("User", backref="department", lazy="dynamic")

    def courses_list(self):
        return [c.strip() for c in (self.courses_offered or "").splitlines() if c.strip()]

    def labs_list(self):
        return [l.strip() for l in (self.laboratories or "").splitlines() if l.strip()]

    def achievements_list(self):
        return [a.strip() for a in (self.achievements or "").splitlines() if a.strip()]

    def __repr__(self):
        return f"<Department {self.code}: {self.name}>"


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    full_name = db.Column(db.String(120), nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="student", index=True)  # admin | faculty | student
    department_id = db.Column(db.Integer, db.ForeignKey("departments.id", ondelete="SET NULL"), nullable=True)
    roll_or_emp_id = db.Column(db.String(40), default="")
    phone = db.Column(db.String(40), default="")
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime, nullable=True)

    # Relationships
    notices = db.relationship("Notice", backref="author", lazy="dynamic")
    resources = db.relationship("StudentResource", backref="uploader", lazy="dynamic")
    activity_logs = db.relationship("ActivityLog", backref="user", lazy="dynamic")

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    @property
    def is_admin(self) -> bool:
        return self.role == "admin"

    @property
    def is_faculty(self) -> bool:
        return self.role == "faculty"

    @property
    def is_staff(self) -> bool:
        return self.role in ("admin", "faculty")

    @property
    def is_student(self) -> bool:
        return self.role == "student"

    @property
    def initials(self) -> str:
        parts = [p for p in self.full_name.strip().split() if p]
        if not parts:
            return "U"
        if len(parts) == 1:
            return parts[0][:2].upper()
        return (parts[0][0] + parts[-1][0]).upper()

    def __repr__(self):
        return f"<User {self.username} ({self.role})>"


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


class Faculty(db.Model):
    __tablename__ = "faculty"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    department_id = db.Column(db.Integer, db.ForeignKey("departments.id", ondelete="CASCADE"), nullable=False, index=True)
    name = db.Column(db.String(120), nullable=False)
    designation = db.Column(db.String(100), nullable=False)
    qualification = db.Column(db.String(160), nullable=False)
    specialization = db.Column(db.String(200), default="")
    experience_years = db.Column(db.Integer, default=0)
    email = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(40), default="")
    office_room = db.Column(db.String(60), default="")
    bio = db.Column(db.Text, default="")
    image_url = db.Column(db.String(300), default="")
    is_hod = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    @property
    def initials(self) -> str:
        cleaned = self.name.replace("Dr.", "").replace("Prof.", "").replace("Mr.", "").replace("Ms.", "").strip()
        parts = [p for p in cleaned.split() if p]
        if not parts:
            return "F"
        if len(parts) == 1:
            return parts[0][:2].upper()
        return (parts[0][0] + parts[-1][0]).upper()

    def __repr__(self):
        return f"<Faculty {self.name}>"


class Notice(db.Model):
    __tablename__ = "notices"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(220), nullable=False)
    slug = db.Column(db.String(240), unique=True, nullable=False, index=True)
    content = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(40), nullable=False, index=True)
    department_id = db.Column(db.Integer, db.ForeignKey("departments.id", ondelete="SET NULL"), nullable=True)
    author_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    attachment_filename = db.Column(db.String(260), default="")
    attachment_original_name = db.Column(db.String(260), default="")
    publish_date = db.Column(db.Date, default=date.today, nullable=False, index=True)
    expiry_date = db.Column(db.Date, nullable=True)
    is_important = db.Column(db.Boolean, default=False, index=True)
    views_count = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    @property
    def is_expired(self) -> bool:
        return bool(self.expiry_date and self.expiry_date < date.today())

    @property
    def is_new(self) -> bool:
        return (date.today() - self.publish_date).days <= 7

    def __repr__(self):
        return f"<Notice {self.id}: {self.title[:30]}>"


class AcademicEvent(db.Model):
    __tablename__ = "academic_events"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(180), nullable=False)
    description = db.Column(db.Text, default="")
    event_type = db.Column(db.String(50), nullable=False, index=True)
    start_date = db.Column(db.Date, nullable=False, index=True)
    end_date = db.Column(db.Date, nullable=True)
    academic_term = db.Column(db.String(60), default="2026–27 Semester I")
    department_id = db.Column(db.Integer, db.ForeignKey("departments.id", ondelete="SET NULL"), nullable=True)
    created_by = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    color = db.Column(db.String(20), default="#1d4ed8")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    TYPE_COLORS = {
        "Semester Start": "#0f766e",
        "Semester End": "#475569",
        "Examination": "#dc2626",
        "Internal Assessment": "#d97706",
        "Holiday": "#16a34a",
        "College Event": "#7c3aed",
        "Workshop": "#0284c7",
        "Submission Deadline": "#e11d48",
    }

    @property
    def effective_color(self) -> str:
        return self.TYPE_COLORS.get(self.event_type, self.color or "#1d4ed8")

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description or "",
            "event_type": self.event_type,
            "start_date": self.start_date.isoformat(),
            "end_date": (self.end_date or self.start_date).isoformat(),
            "academic_term": self.academic_term or "",
            "department": self.department.name if self.department else "All Departments",
            "color": self.effective_color,
        }

    def __repr__(self):
        return f"<AcademicEvent {self.title}>"


class Facility(db.Model):
    __tablename__ = "facilities"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(140), nullable=False)
    slug = db.Column(db.String(160), unique=True, nullable=False, index=True)
    category = db.Column(db.String(60), nullable=False, index=True)
    short_desc = db.Column(db.String(240), nullable=False)
    description = db.Column(db.Text, nullable=False)
    amenities = db.Column(db.Text, default="")
    operating_hours = db.Column(db.String(120), default="Mon–Sat: 8:30 AM – 6:00 PM")
    location = db.Column(db.String(140), default="Main Campus")
    capacity = db.Column(db.String(60), default="")
    contact_person = db.Column(db.String(120), default="")
    image_url = db.Column(db.String(300), default="")
    icon_class = db.Column(db.String(60), default="bi-building")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def amenities_list(self):
        return [a.strip() for a in (self.amenities or "").splitlines() if a.strip()]

    def __repr__(self):
        return f"<Facility {self.name}>"


class StudentResource(db.Model):
    __tablename__ = "student_resources"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, default="")
    category = db.Column(db.String(50), nullable=False, index=True)
    department_id = db.Column(db.Integer, db.ForeignKey("departments.id", ondelete="SET NULL"), nullable=True)
    semester = db.Column(db.String(30), default="All Semesters")
    subject_code = db.Column(db.String(30), default="")
    file_filename = db.Column(db.String(260), default="")
    file_original_name = db.Column(db.String(260), default="")
    file_size = db.Column(db.Integer, default=0)
    external_url = db.Column(db.String(400), default="")
    uploaded_by = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    download_count = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    @property
    def is_external(self) -> bool:
        return bool(self.external_url and not self.file_filename)

    @property
    def formatted_size(self) -> str:
        size = self.file_size or 0
        if size < 1024:
            return f"{size} B"
        if size < 1024 * 1024:
            return f"{size / 1024:.1f} KB"
        return f"{size / (1024 * 1024):.2f} MB"

    def __repr__(self):
        return f"<StudentResource {self.title}>"


class CollegeEvent(db.Model):
    __tablename__ = "college_events"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(180), nullable=False)
    slug = db.Column(db.String(200), unique=True, nullable=False, index=True)
    description = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(50), nullable=False, index=True)
    event_date = db.Column(db.Date, nullable=False, index=True)
    event_time = db.Column(db.String(60), default="10:00 AM – 4:00 PM")
    venue = db.Column(db.String(140), nullable=False)
    organizer = db.Column(db.String(140), default="Student Council")
    department_id = db.Column(db.Integer, db.ForeignKey("departments.id", ondelete="SET NULL"), nullable=True)
    status = db.Column(db.String(20), default="upcoming", index=True)  # upcoming | completed
    image_url = db.Column(db.String(300), default="")
    highlights = db.Column(db.Text, default="")
    is_featured = db.Column(db.Boolean, default=False)
    created_by = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    gallery_items = db.relationship("EventGallery", backref="event", lazy="dynamic", cascade="all, delete-orphan")

    def highlights_list(self):
        return [h.strip() for h in (self.highlights or "").splitlines() if h.strip()]

    @property
    def computed_status(self) -> str:
        if self.status == "completed":
            return "completed"
        return "upcoming" if self.event_date >= date.today() else "completed"

    def __repr__(self):
        return f"<CollegeEvent {self.title}>"


class EventGallery(db.Model):
    __tablename__ = "event_gallery"

    id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(db.Integer, db.ForeignKey("college_events.id", ondelete="SET NULL"), nullable=True)
    title = db.Column(db.String(140), nullable=False)
    caption = db.Column(db.String(280), default="")
    category = db.Column(db.String(50), default="Campus")
    image_url = db.Column(db.String(300), nullable=False)
    uploaded_by = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<EventGallery {self.title}>"


class Notification(db.Model):
    __tablename__ = "notifications"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(180), nullable=False)
    message = db.Column(db.Text, nullable=False)
    notif_type = db.Column(db.String(40), default="announcement", index=True)
    link_url = db.Column(db.String(300), default="")
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=True, index=True)
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)

    reads = db.relationship("NotificationRead", backref="notification", lazy="dynamic", cascade="all, delete-orphan")

    def is_read_by(self, user) -> bool:
        if not user or not user.is_authenticated:
            return True
        if self.user_id == user.id:
            return self.is_read
        return NotificationRead.query.filter_by(notification_id=self.id, user_id=user.id).first() is not None

    def __repr__(self):
        return f"<Notification {self.title}>"


class NotificationRead(db.Model):
    __tablename__ = "notification_reads"
    __table_args__ = (db.UniqueConstraint("notification_id", "user_id", name="uq_notif_user_read"),)

    id = db.Column(db.Integer, primary_key=True)
    notification_id = db.Column(db.Integer, db.ForeignKey("notifications.id", ondelete="CASCADE"), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    read_at = db.Column(db.DateTime, default=datetime.utcnow)


class ActivityLog(db.Model):
    __tablename__ = "activity_logs"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    action = db.Column(db.String(80), nullable=False)
    entity_type = db.Column(db.String(50), default="")
    entity_id = db.Column(db.Integer, nullable=True)
    details = db.Column(db.String(360), default="")
    ip_address = db.Column(db.String(64), default="")
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)

    def __repr__(self):
        return f"<ActivityLog {self.action}>"
