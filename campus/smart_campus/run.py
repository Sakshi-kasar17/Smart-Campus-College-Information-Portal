import os
from app import create_app, db
from app.utils.seed import seed_database

app = create_app()


def init_app_data():
    """Ensure SQLite tables exist and initial demo data is populated."""
    with app.app_context():
        db.create_all()
        seeded = seed_database()
        if seeded:
            print("Smart Campus database initialized with realistic demo content.")


if __name__ == "__main__":
    init_app_data()
    port = int(os.environ.get("PORT", 5000))
    debug_mode = os.environ.get("FLASK_DEBUG", "0") == "1"
    print(f"\n====================================================")
    print(f"  SMART CAMPUS – COLLEGE INFORMATION PORTAL")
    print(f"  Running at: http://127.0.0.1:{port}")
    print(f"  Demo Login: admin / Admin@123")
    print(f"              faculty / Faculty@123")
    print(f"              student / Student@123")
    print(f"====================================================\n")
    app.run(host="127.0.0.1", port=port, debug=debug_mode)
