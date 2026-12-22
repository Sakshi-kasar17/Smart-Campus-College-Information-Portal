import io
from datetime import date, timedelta
import pytest
from config import TestingConfig
from app import create_app, db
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
    ActivityLog,
    User,
)
from app.utils.seed import seed_database


@pytest.fixture()
def app(tmp_path):
    class TempTestingConfig(TestingConfig):
        NOTICE_UPLOAD_FOLDER = str(tmp_path / "notices")
        RESOURCE_UPLOAD_FOLDER = str(tmp_path / "resources")
        IMAGE_UPLOAD_FOLDER = str(tmp_path / "images")

    flask_app = create_app(TempTestingConfig)
    with flask_app.app_context():
        db.create_all()
        seed_database()
        yield flask_app
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


def login(client, username, password):
    return client.post(
        "/login",
        data={"identifier": username, "password": password},
        follow_redirects=True,
    )


def test_public_pages_render(client):
    for route in [
        "/",
        "/departments/",
        "/notices/",
        "/calendar/",
        "/facilities/",
        "/resources/",
        "/events/",
        "/events/gallery",
        "/faculty/",
        "/contact",
        "/search?q=Computer",
        "/login",
        "/register",
    ]:
        resp = client.get(route)
        assert resp.status_code == 200, f"Failed on {route}: {resp.status_code}"


def test_database_relationships_and_seed(app):
    with app.app_context():
        assert Department.query.count() >= 5
        assert Faculty.query.count() >= 10
        assert Notice.query.count() >= 8
        assert AcademicEvent.query.count() >= 12
        assert Facility.query.count() >= 9
        assert StudentResource.query.count() >= 10
        assert CollegeEvent.query.count() >= 8
        assert EventGallery.query.count() >= 6
        assert Notification.query.count() >= 6
        assert ActivityLog.query.count() >= 5

        cs = Department.query.filter_by(code="CS").first()
        assert cs is not None
        assert cs.faculty_members.count() >= 3


def test_authentication_flow(client):
    # Invalid login fails gracefully
    resp = login(client, "admin", "WrongPassword")
    assert b"Invalid username/email or password" in resp.data

    # Valid admin login succeeds
    resp = login(client, "admin", "Admin@123")
    assert b"Smart Campus Analytics" in resp.data

    # Logout redirects cleanly
    resp = client.post("/logout", follow_redirects=True)
    assert b"signed out securely" in resp.data


def test_role_based_permissions(client):
    # Anonymous redirected from admin dashboard
    resp = client.get("/admin/", follow_redirects=False)
    assert resp.status_code == 302

    # Student blocked from admin dashboard & notice creation
    login(client, "student", "Student@123")
    assert client.get("/admin/").status_code == 403
    assert client.get("/notices/new").status_code == 403
    assert client.get("/departments/new").status_code == 403
    client.post("/logout")

    # Faculty allowed to publish notice, blocked from admin dashboard
    login(client, "faculty", "Faculty@123")
    assert client.get("/notices/new").status_code == 200
    assert client.get("/admin/").status_code == 403
    client.post("/logout")

    # Admin has full access
    login(client, "admin", "Admin@123")
    assert client.get("/admin/").status_code == 200
    assert client.get("/departments/new").status_code == 200


def test_department_crud(client, app):
    login(client, "admin", "Admin@123")
    resp = client.post(
        "/departments/new",
        data={
            "code": "BIO",
            "name": "Biotechnology",
            "short_desc": "Modern molecular biology, genetics, and bioinformatics programs.",
            "description": "The Department of Biotechnology combines lab science with computational genomics.",
            "hod_name": "Dr. Kavita Rao",
            "student_count": 140,
            "established_year": 2015,
        },
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert b"Biotechnology" in resp.data

    with app.app_context():
        dept = Department.query.filter_by(code="BIO").first()
        assert dept is not None
        resp_del = client.post(f"/departments/{dept.id}/delete", follow_redirects=True)
        assert resp_del.status_code == 200
        assert Department.query.filter_by(code="BIO").first() is None


def test_notice_creation_pdf_upload_and_export(client, app):
    login(client, "faculty", "Faculty@123")
    fake_pdf = (io.BytesIO(b"%PDF-1.4\n1 0 obj<<>>endobj\ntrailer<<>>\n%%EOF"), "syllabus_note.pdf")
    resp = client.post(
        "/notices/new",
        data={
            "title": "Pytest Automated Lab Notice",
            "category": "Department",
            "department_id": 1,
            "publish_date": date.today().isoformat(),
            "expiry_date": (date.today() + timedelta(days=10)).isoformat(),
            "content": "This is a test circular verifying PDF upload and notification broadcast.",
            "is_important": "y",
            "attachment": fake_pdf,
        },
        content_type="multipart/form-data",
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert b"Pytest Automated Lab Notice" in resp.data

    with app.app_context():
        notice = Notice.query.filter_by(title="Pytest Automated Lab Notice").first()
        assert notice is not None
        assert notice.attachment_filename.endswith(".pdf")

        pdf_resp = client.get(f"/notices/{notice.id}/pdf")
        assert pdf_resp.status_code == 200
        assert pdf_resp.mimetype == "application/pdf"
        assert pdf_resp.data.startswith(b"%PDF")


def test_academic_calendar_api_and_pdf(client):
    api_resp = client.get("/calendar/api/events")
    assert api_resp.status_code == 200
    data = api_resp.get_json()
    assert isinstance(data, list) and len(data) >= 12

    pdf_resp = client.get("/calendar/export-pdf")
    assert pdf_resp.status_code == 200
    assert pdf_resp.mimetype == "application/pdf"
    assert pdf_resp.data.startswith(b"%PDF")


def test_resource_download_increments_counter(client, app):
    with app.app_context():
        res = StudentResource.query.filter(StudentResource.file_filename != "").first()
        assert res is not None
        before = res.download_count
        resp = client.get(f"/resources/{res.id}/download")
        assert resp.status_code == 200
        assert resp.mimetype == "application/pdf"
        db.session.refresh(res)
        assert res.download_count == before + 1


def test_event_management_and_global_search(client):
    login(client, "admin", "Admin@123")
    resp = client.post(
        "/events/new",
        data={
            "title": "National AI Research Colloquium",
            "category": "Seminar",
            "event_date": (date.today() + timedelta(days=15)).isoformat(),
            "event_time": "10:00 AM – 3:00 PM",
            "venue": "Main Auditorium",
            "organizer": "CS Department",
            "department_id": 0,
            "status": "upcoming",
            "description": "A national colloquium featuring researchers from leading universities.",
            "is_featured": "y",
        },
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert b"National AI Research Colloquium" in resp.data

    # Global search finds the newly created event
    search_resp = client.get("/search?q=Colloquium")
    assert search_resp.status_code == 200
    assert b"National AI Research Colloquium" in search_resp.data


def test_notifications_mark_read(client):
    login(client, "student", "Student@123")
    resp = client.get("/notifications")
    assert resp.status_code == 200
    mark = client.post("/notifications/read-all", follow_redirects=True)
    assert mark.status_code == 200
    assert b"All notifications marked as read" in mark.data
