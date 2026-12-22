from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import (
    StringField,
    PasswordField,
    BooleanField,
    TextAreaField,
    SelectField,
    DateField,
    IntegerField,
    SubmitField,
)
from wtforms.validators import DataRequired, Email, Length, Optional, EqualTo, NumberRange, URL


NOTICE_CATEGORIES = [
    ("Examination", "Examination"),
    ("Admissions", "Admissions"),
    ("Academic", "Academic"),
    ("Department", "Department"),
    ("Events", "Events"),
    ("General", "General Announcements"),
]

CALENDAR_TYPES = [
    ("Semester Start", "Semester Start"),
    ("Semester End", "Semester End"),
    ("Examination", "Examination"),
    ("Internal Assessment", "Internal Assessment"),
    ("Holiday", "Holiday"),
    ("College Event", "College Event"),
    ("Workshop", "Workshop"),
    ("Submission Deadline", "Submission Deadline"),
]

RESOURCE_CATEGORIES = [
    ("Syllabus", "Syllabus PDF"),
    ("Question Paper", "Previous Year Question Paper"),
    ("Study Material", "Study Material"),
    ("Practical Manual", "Practical Manual"),
    ("Assignment", "Assignment Resource"),
    ("Academic Form", "Academic Form"),
    ("Scholarship", "Scholarship Information"),
    ("Educational Link", "Educational Link"),
]

EVENT_CATEGORIES = [
    ("Technical", "Technical Event"),
    ("Cultural", "Cultural Festival"),
    ("Sports", "Sports Event"),
    ("Workshop", "Workshop"),
    ("Seminar", "Seminar"),
    ("Guest Lecture", "Guest Lecture"),
    ("Achievement", "Student Achievement"),
    ("Celebration", "College Celebration"),
]

FACILITY_CATEGORIES = [
    ("Library", "Library"),
    ("Computer Lab", "Computer Laboratory"),
    ("Science Lab", "Science Laboratory"),
    ("Sports", "Sports Facility"),
    ("Classroom", "Classroom"),
    ("Seminar Hall", "Seminar Hall"),
    ("Auditorium", "Auditorium"),
    ("Canteen", "Canteen & Dining"),
    ("Infrastructure", "Campus Infrastructure"),
]

SEMESTERS = [
    ("All Semesters", "All Semesters"),
    ("Semester I", "Semester I"),
    ("Semester II", "Semester II"),
    ("Semester III", "Semester III"),
    ("Semester IV", "Semester IV"),
    ("Semester V", "Semester V"),
    ("Semester VI", "Semester VI"),
]


class LoginForm(FlaskForm):
    identifier = StringField("Username or Email", validators=[DataRequired(), Length(min=3, max=120)])
    password = PasswordField("Password", validators=[DataRequired(), Length(min=4, max=128)])
    remember_me = BooleanField("Keep me signed in")
    submit = SubmitField("Sign In")


class RegisterForm(FlaskForm):
    full_name = StringField("Full Name", validators=[DataRequired(), Length(min=2, max=120)])
    username = StringField("Username", validators=[DataRequired(), Length(min=3, max=64)])
    email = StringField("College Email", validators=[DataRequired(), Email(), Length(max=120)])
    department_id = SelectField("Department", coerce=int, validators=[Optional()])
    roll_or_emp_id = StringField("Student Roll No.", validators=[Optional(), Length(max=40)])
    password = PasswordField("Password", validators=[DataRequired(), Length(min=6, max=128)])
    confirm_password = PasswordField(
        "Confirm Password",
        validators=[DataRequired(), EqualTo("password", message="Passwords must match.")],
    )
    submit = SubmitField("Create Student Account")


class DepartmentForm(FlaskForm):
    code = StringField("Department Code", validators=[DataRequired(), Length(min=2, max=16)])
    name = StringField("Department Name", validators=[DataRequired(), Length(min=3, max=120)])
    short_desc = StringField("Short Summary", validators=[DataRequired(), Length(min=10, max=260)])
    description = TextAreaField("Full Description", validators=[DataRequired(), Length(min=20)])
    vision = TextAreaField("Vision", validators=[Optional()])
    mission = TextAreaField("Mission", validators=[Optional()])
    hod_name = StringField("HOD Name", validators=[DataRequired(), Length(max=120)])
    hod_email = StringField("HOD Email", validators=[Optional(), Email(), Length(max=120)])
    hod_qualification = StringField("HOD Qualification", validators=[Optional(), Length(max=160)])
    hod_message = TextAreaField("HOD Message", validators=[Optional()])
    courses_offered = TextAreaField("Courses Offered (one per line)", validators=[Optional()])
    laboratories = TextAreaField("Laboratories (one per line)", validators=[Optional()])
    achievements = TextAreaField("Achievements (one per line)", validators=[Optional()])
    contact_email = StringField("Contact Email", validators=[Optional(), Email(), Length(max=120)])
    contact_phone = StringField("Contact Phone", validators=[Optional(), Length(max=40)])
    location_building = StringField("Building / Wing", validators=[Optional(), Length(max=120)])
    student_count = IntegerField("Student Strength", validators=[Optional(), NumberRange(min=0, max=50000)])
    established_year = IntegerField("Established Year", validators=[Optional(), NumberRange(min=1900, max=2030)])
    image = FileField("Department Photograph", validators=[Optional(), FileAllowed(["jpg", "jpeg", "png", "webp"], "Images only.")])
    submit = SubmitField("Save Department")


class FacultyForm(FlaskForm):
    name = StringField("Full Name", validators=[DataRequired(), Length(min=2, max=120)])
    designation = StringField("Designation", validators=[DataRequired(), Length(max=100)])
    department_id = SelectField("Department", coerce=int, validators=[DataRequired()])
    qualification = StringField("Qualification", validators=[DataRequired(), Length(max=160)])
    specialization = StringField("Specialization", validators=[Optional(), Length(max=200)])
    experience_years = IntegerField("Experience (Years)", validators=[Optional(), NumberRange(min=0, max=60)])
    email = StringField("Email", validators=[DataRequired(), Email(), Length(max=120)])
    phone = StringField("Contact Phone", validators=[Optional(), Length(max=40)])
    office_room = StringField("Office / Cabin", validators=[Optional(), Length(max=60)])
    bio = TextAreaField("Short Biography", validators=[Optional()])
    is_hod = BooleanField("Head of Department (HOD)")
    image = FileField("Photograph", validators=[Optional(), FileAllowed(["jpg", "jpeg", "png", "webp"], "Images only.")])
    submit = SubmitField("Save Faculty Profile")


class NoticeForm(FlaskForm):
    title = StringField("Notice Title", validators=[DataRequired(), Length(min=4, max=220)])
    category = SelectField("Category", choices=NOTICE_CATEGORIES, validators=[DataRequired()])
    department_id = SelectField("Department Scope", coerce=int, validators=[Optional()])
    content = TextAreaField("Notice Content", validators=[DataRequired(), Length(min=10)])
    publish_date = DateField("Publication Date", validators=[DataRequired()])
    expiry_date = DateField("Expiry Date (Optional)", validators=[Optional()])
    is_important = BooleanField("Mark as Important / Pin Announcement")
    attachment = FileField(
        "PDF Attachment (Optional)",
        validators=[Optional(), FileAllowed(["pdf"], "Only PDF files are allowed for notice attachments.")],
    )
    submit = SubmitField("Publish Notice")


class AcademicEventForm(FlaskForm):
    title = StringField("Event Title", validators=[DataRequired(), Length(min=3, max=180)])
    event_type = SelectField("Category", choices=CALENDAR_TYPES, validators=[DataRequired()])
    academic_term = StringField("Academic Term", validators=[DataRequired(), Length(max=60)])
    department_id = SelectField("Department Scope", coerce=int, validators=[Optional()])
    start_date = DateField("Start Date", validators=[DataRequired()])
    end_date = DateField("End Date (Optional)", validators=[Optional()])
    description = TextAreaField("Description", validators=[Optional()])
    submit = SubmitField("Save Calendar Event")


class FacilityForm(FlaskForm):
    name = StringField("Facility Name", validators=[DataRequired(), Length(min=2, max=140)])
    category = SelectField("Category", choices=FACILITY_CATEGORIES, validators=[DataRequired()])
    short_desc = StringField("Short Summary", validators=[DataRequired(), Length(min=10, max=240)])
    description = TextAreaField("Detailed Description", validators=[DataRequired(), Length(min=15)])
    amenities = TextAreaField("Available Amenities (one per line)", validators=[Optional()])
    operating_hours = StringField("Operating Hours", validators=[Optional(), Length(max=120)])
    location = StringField("Campus Location", validators=[Optional(), Length(max=140)])
    capacity = StringField("Capacity", validators=[Optional(), Length(max=60)])
    contact_person = StringField("In-Charge / Contact", validators=[Optional(), Length(max=120)])
    image = FileField("Facility Photograph", validators=[Optional(), FileAllowed(["jpg", "jpeg", "png", "webp"], "Images only.")])
    submit = SubmitField("Save Facility")


class ResourceForm(FlaskForm):
    title = StringField("Resource Title", validators=[DataRequired(), Length(min=3, max=200)])
    category = SelectField("Resource Type", choices=RESOURCE_CATEGORIES, validators=[DataRequired()])
    department_id = SelectField("Department", coerce=int, validators=[Optional()])
    semester = SelectField("Semester", choices=SEMESTERS, validators=[DataRequired()])
    subject_code = StringField("Subject Code", validators=[Optional(), Length(max=30)])
    description = TextAreaField("Description", validators=[Optional()])
    external_url = StringField("External URL (for Educational Links)", validators=[Optional(), URL(message="Enter a valid URL starting with http:// or https://"), Length(max=400)])
    file = FileField(
        "Upload File (PDF, DOC, PPT, XLS, ZIP, TXT)",
        validators=[Optional(), FileAllowed(["pdf", "doc", "docx", "ppt", "pptx", "xls", "xlsx", "txt", "zip"], "Unsupported document type.")],
    )
    submit = SubmitField("Save Resource")


class CollegeEventForm(FlaskForm):
    title = StringField("Event Title", validators=[DataRequired(), Length(min=3, max=180)])
    category = SelectField("Category", choices=EVENT_CATEGORIES, validators=[DataRequired()])
    event_date = DateField("Event Date", validators=[DataRequired()])
    event_time = StringField("Time Slot", validators=[Optional(), Length(max=60)])
    venue = StringField("Venue", validators=[DataRequired(), Length(max=140)])
    organizer = StringField("Organizer", validators=[Optional(), Length(max=140)])
    department_id = SelectField("Department", coerce=int, validators=[Optional()])
    status = SelectField("Status", choices=[("upcoming", "Upcoming"), ("completed", "Completed")], validators=[DataRequired()])
    description = TextAreaField("Description", validators=[DataRequired(), Length(min=15)])
    highlights = TextAreaField("Key Highlights (one per line)", validators=[Optional()])
    is_featured = BooleanField("Feature on Homepage")
    image = FileField("Cover Photograph", validators=[Optional(), FileAllowed(["jpg", "jpeg", "png", "webp"], "Images only.")])
    submit = SubmitField("Save Event")


class GalleryUploadForm(FlaskForm):
    title = StringField("Photo Title", validators=[DataRequired(), Length(min=2, max=140)])
    caption = StringField("Caption", validators=[Optional(), Length(max=280)])
    category = SelectField(
        "Category",
        choices=[
            ("Campus", "Campus Life"),
            ("Technical", "Technical"),
            ("Cultural", "Cultural"),
            ("Sports", "Sports"),
            ("Laboratories", "Laboratories"),
            ("Events", "Events"),
        ],
        validators=[DataRequired()],
    )
    event_id = SelectField("Linked Event (Optional)", coerce=int, validators=[Optional()])
    image = FileField("Photograph", validators=[DataRequired(), FileAllowed(["jpg", "jpeg", "png", "webp"], "Images only.")])
    submit = SubmitField("Add to Gallery")


class AdminCreateUserForm(FlaskForm):
    full_name = StringField("Full Name", validators=[DataRequired(), Length(min=2, max=120)])
    username = StringField("Username", validators=[DataRequired(), Length(min=3, max=64)])
    email = StringField("Email", validators=[DataRequired(), Email(), Length(max=120)])
    role = SelectField("Role", choices=[("student", "Student"), ("faculty", "Faculty"), ("admin", "Admin")], validators=[DataRequired()])
    department_id = SelectField("Department", coerce=int, validators=[Optional()])
    roll_or_emp_id = StringField("Roll / Employee ID", validators=[Optional(), Length(max=40)])
    password = PasswordField("Password", validators=[DataRequired(), Length(min=6, max=128)])
    submit = SubmitField("Create Account")
