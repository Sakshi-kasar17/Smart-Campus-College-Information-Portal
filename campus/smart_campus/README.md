# SMART CAMPUS — College Information Portal

A complete, modern, full-stack web application built with **Python Flask, SQLAlchemy, SQLite, Bootstrap 5, Chart.js, and ReportLab** for **Crestview College of Science & Technology**.

Designed for **Windows 10/11 & VS Code**, ideal for a **B.Sc. Computer Science capstone / project demonstration**.

---

## Project Objectives

1. Provide a unified, role-based digital information portal for students, faculty, and administrators.
2. Centralize department directories, official notices, academic calendars, facilities, faculty profiles, student resources, and campus events.
3. Deliver genuine PDF generation (ReportLab), secure file uploads, live database analytics (Chart.js), and per-user notifications.

---

## Key Features

- **Modern Responsive UI/UX**: Custom academic navy & gold theme, editorial serif + sans-serif typography, smooth animations, **Light / Dark mode toggle**, and mobile-friendly layouts.
- **Role-Based Authentication**: Secure `Flask-Login` authentication with Werkzeug password hashing, CSRF protection (`Flask-WTF`), and strict permissions for **Admin**, **Faculty**, and **Student** roles.
- **Department Management**: Directory and rich detail pages (Vision, Mission, HOD message, Courses, Laboratories, Achievements, Faculty list, Department notices & resources). Full CRUD for Admin; department updates for authorized Faculty.
- **Dynamic Notice Board**: Six categories (`Examination`, `Admissions`, `Academic`, `Department`, `Events`, `General`), PDF attachment uploads, important pinning, expiry dates, view counter, search/filtering, and **instant ReportLab Official PDF export**.
- **Interactive Academic Calendar**: Monthly color-coded calendar grid (`Semester Start/End`, `Examination`, `Internal Assessment`, `Holiday`, `College Event`, `Workshop`, `Submission Deadline`), detail popup modal, JSON API, and **printable PDF calendar export**.
- **Student Resource Center**: Syllabus PDFs, past question papers, study materials, practical manuals, assignments, academic forms, scholarships, and external educational links with real ReportLab-generated sample PDFs and download counters.
- **College Facilities**: Library, computer labs, science labs, auditorium, seminar halls, smart classrooms, sports complex, canteen, and green campus infrastructure.
- **Events & Photo Gallery**: Upcoming/completed event sections, category filters, event highlights, and interactive lightbox gallery.
- **Faculty Directory**: Searchable, department-filterable profiles with designation, qualification, specialization, experience, and contact info.
- **Admin Dashboard**: Real-time SQLite KPIs, three interactive **Chart.js** charts (dark-mode aware), recent activity audit logs, quick-create actions, and full user management console.
- **Notification Center & Global Search**: Per-user read/unread tracking across broadcast notices/updates, plus global multi-category search modal & results page.

---

## Technology Stack

| Layer | Technology |
|-------|------------|
| Backend | Python 3.12, Flask 3.1, Flask-SQLAlchemy, Flask-Login, Flask-WTF |
| Database | SQLite (11 relational tables + read tracking table) |
| Frontend | HTML5, CSS3, JavaScript, Bootstrap 5.3, Bootstrap Icons |
| Analytics | Chart.js 4.4 |
| PDF Engine | ReportLab 4.2 |
| Testing | pytest |

---

## Project Structure

```text
smart_campus/
├── app/
│   ├── __init__.py          # App factory, extensions, blueprints, error handlers
│   ├── models.py            # 11+ SQLAlchemy relational database models
│   ├── forms.py             # Flask-WTF forms & server-side validation
│   ├── routes/              # Modular blueprints (main, auth, departments, notices, etc.)
│   ├── templates/           # Jinja2 templates across all modules & error pages
│   ├── static/
│   │   ├── css/style.css    # Custom academic design system (Light & Dark mode)
│   │   ├── js/main.js       # Theme toggle, reveal animations, lightbox, confirmations
│   │   ├── images/          # Local high-res campus & facility photography
│   │   └── uploads/         # Uploaded notice PDFs, resources & images
│   └── utils/
│       ├── helpers.py       # RBAC decorators, safe uploads, activity logs, notifications
│       ├── pdf_generator.py # ReportLab PDF generators
│       └── seed.py          # Idempotent demo data + sample PDF seeder
├── instance/                # SQLite database (auto-created)
├── tests/
│   └── test_smart_campus.py # Comprehensive pytest test suite
├── config.py                # Environment-based configuration
├── requirements.txt
├── run.py                   # Application entry point
├── start_portal.bat         # One-click Windows launcher
├── .env.example
├── .gitignore
└── README.md
```

---

## Demo Account Credentials

| Role | Username | Password | Permissions |
|------|----------|----------|-------------|
| **Admin** | `admin` | `Admin@123` | Full system access, dashboard, analytics, user & CRUD management |
| **Faculty** | `faculty` | `Faculty@123` | Publish notices, upload resources, add events, edit own department |
| **Student** | `student` | `Student@123` | Browse notices, calendar, resources, events, facilities & notifications |

*(Quick auto-fill buttons are built right into the Sign In page!)*

---

## Running on Windows / VS Code

### Option 1 — One-Click Launcher
Double-click `start_portal.bat` inside `smart_campus/`. It starts the portal and opens your browser at `http://127.0.0.1:5000`.

### Option 2 — Terminal
```powershell
cd c:\campus\smart_campus
.\.venv\Scripts\python.exe run.py
```

### Fresh Setup (if moving to another PC)
```powershell
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt
.\.venv\Scripts\python.exe run.py
```
The SQLite database and all demo content (including downloadable PDFs) are initialized automatically on first launch.

---

## Running Automated Tests

```powershell
cd c:\campus\smart_campus
.\.venv\Scripts\python.exe -m pytest -v
```
Tests verify public pages, database relationships, authentication, role-based access control, department CRUD, notice creation with PDF upload & ReportLab export, calendar API & PDF export, resource download tracking, event management, global search, and notification read status.
