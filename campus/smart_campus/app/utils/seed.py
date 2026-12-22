import os
from datetime import date, datetime, timedelta
from flask import current_app
from app import db
from app.models import (
    Department,
    User,
    Faculty,
    Notice,
    AcademicEvent,
    Facility,
    StudentResource,
    CollegeEvent,
    EventGallery,
    Notification,
    ActivityLog,
)
from app.utils.helpers import slugify
from app.utils.pdf_generator import write_sample_resource_pdf, generate_notice_pdf


def seed_database():
    """Populate the SQLite database with rich, realistic demo data (idempotent)."""
    if User.query.first() is not None:
        return False

    today = date.today()
    month_start = date(today.year, today.month, 1)

    # 1. Departments
    departments_data = [
        {
            "code": "CS",
            "name": "Computer Science",
            "short_desc": "AI, Data Science, Full-Stack Systems, and Cybersecurity excellence with modern computing labs.",
            "description": (
                "The Department of Computer Science at Crestview College is a premier center for undergraduate "
                "computing education and applied research. Established in 1998, the department blends strong "
                "theoretical foundations in algorithms, operating systems, and database architecture with hands-on "
                "software engineering, artificial intelligence, cloud computing, and cybersecurity labs."
            ),
            "vision": "To cultivate globally competent computing professionals who innovate responsibly for society.",
            "mission": (
                "Deliver rigorous, project-driven computer science curricula; foster industry collaboration and "
                "undergraduate research; encourage ethical technology leadership and lifelong learning."
            ),
            "hod_name": "Dr. Ananya Deshmukh",
            "hod_email": "hod.cs@crestview.edu",
            "hod_qualification": "Ph.D. in Computer Science (IIT Bombay), M.Tech.",
            "hod_message": "Our students graduate not just with degrees, but with portfolios of real software built collaboratively.",
            "courses_offered": "B.Sc. Computer Science (3 Years)\nM.Sc. Computer Science (2 Years)\nCertificate in Full-Stack Web Development\nMinor in Artificial Intelligence & Data Analytics",
            "laboratories": "AI & Machine Learning Research Lab (60 Workstations)\nSystems & Networking Lab (Cisco Certified)\nSoftware Engineering & Cloud Studio\nOpen Source & Linux Computing Lab",
            "achievements": "Winners of Smart India Hackathon Software Edition 2025\n94% Campus Placement Rate in 2025–26\n18 Student-Authored Papers Published in IEEE & Springer Conferences\nNAAC Best Academic Department Citation (2025)",
            "image_url": "images/dept_cs.jpg",
            "contact_email": "cs@crestview.edu",
            "contact_phone": "+91 20 2560 4411",
            "location_building": "Turing Block, 2nd & 3rd Floor",
            "student_count": 420,
            "established_year": 1998,
        },
        {
            "code": "MATH",
            "name": "Mathematics & Statistics",
            "short_desc": "Pure mathematics, applied modeling, actuarial methods, and statistical computing.",
            "description": (
                "The Department of Mathematics & Statistics builds the analytical backbone for every science "
                "and technology program on campus. Combining classical rigor with computational tools such as "
                "Python, R, and MATLAB, the department prepares graduates for research, quantitative finance, "
                "data science, and teaching careers."
            ),
            "vision": "To inspire analytical curiosity and mathematical precision across interdisciplinary domains.",
            "mission": (
                "Promote deep conceptual understanding; integrate computational modeling into coursework; "
                "nurture problem-solving excellence through Olympiads and research seminars."
            ),
            "hod_name": "Dr. Rajesh Kulkarni",
            "hod_email": "hod.math@crestview.edu",
            "hod_qualification": "Ph.D. in Applied Mathematics, M.Sc.",
            "hod_message": "Mathematics is the quiet engine powering modern computing, economics, and scientific discovery.",
            "courses_offered": "B.Sc. Mathematics\nB.Sc. Statistics & Data Science\nM.Sc. Applied Mathematics\nAdd-on Course in R & Statistical Modeling",
            "laboratories": "Computational Mathematics & R Studio Lab\nStatistical Simulation & Analytics Center",
            "achievements": "1st Rank in Inter-University Mathematics Olympiad 2025\nUniversity Gold Medalists for 4 Consecutive Years\nDST-FIST Grant Recipient for Analytical Computing",
            "image_url": "images/hero_campus.jpg",
            "contact_email": "math@crestview.edu",
            "contact_phone": "+91 20 2560 4422",
            "location_building": "Euler Wing, 1st Floor",
            "student_count": 265,
            "established_year": 1998,
        },
        {
            "code": "PHY",
            "name": "Physics",
            "short_desc": "Experimental optics, quantum concepts, astrophysics, and material science laboratories.",
            "description": (
                "The Department of Physics offers an immersive environment for studying the fundamental laws "
                "of nature through theory and precision experimentation. Equipped with laser optics benches, "
                "spectrometers, and astrophysics observation tools, students explore both classical mechanics "
                "and emerging quantum technologies."
            ),
            "vision": "To advance scientific temperament through experimental inquiry and physical discovery.",
            "mission": (
                "Provide modern laboratory exposure; mentor undergraduate research projects; build bridges "
                "between fundamental physics and sustainable engineering."
            ),
            "hod_name": "Dr. Meera Iyer",
            "hod_email": "hod.phy@crestview.edu",
            "hod_qualification": "Ph.D. in Condensed Matter Physics",
            "hod_message": "Every breakthrough begins with careful observation and an unafraid question in the laboratory.",
            "courses_offered": "B.Sc. Physics\nM.Sc. Physics (Photonics & Materials)\nCertificate in Astronomy & Astrophysics",
            "laboratories": "Laser Optics & Photonics Laboratory\nNuclear & Solid-State Physics Lab\nGeneral Mechanics & Acoustics Lab",
            "achievements": "ISRO Student Outreach Partner College\n3 Patents Filed in Solar Thin-Film Materials\nHosted National Undergraduate Physics Symposium 2026",
            "image_url": "images/dept_science.jpg",
            "contact_email": "physics@crestview.edu",
            "contact_phone": "+91 20 2560 4433",
            "location_building": "Raman Science Block, Ground Floor",
            "student_count": 210,
            "established_year": 1999,
        },
        {
            "code": "ELEC",
            "name": "Electronics & IoT",
            "short_desc": "Embedded systems, robotics, VLSI fundamentals, microcontrollers, and smart sensors.",
            "description": (
                "Bridging hardware and intelligent software, the Department of Electronics & IoT equips students "
                "with hands-on skills in digital circuit design, ARM microcontrollers, PCB prototyping, sensor "
                "networks, and robotics. Dedicated maker spaces allow students to build working prototypes."
            ),
            "vision": "To shape agile hardware innovators driving the future of connected embedded technologies.",
            "mission": (
                "Strengthen practical circuit design skills; foster interdisciplinary IoT projects; "
                "maintain active maker spaces with industry-grade instrumentation."
            ),
            "hod_name": "Dr. Vikram Joshi",
            "hod_email": "hod.elec@crestview.edu",
            "hod_qualification": "Ph.D. in Embedded Systems & VLSI",
            "hod_message": "When students watch their own circuit blink, sense, and connect to the cloud, engineering clicks.",
            "courses_offered": "B.Sc. Electronic Science\nCertificate in Internet of Things (IoT)\nDiploma in Robotics & Automation",
            "laboratories": "Embedded Systems & Arduino/ESP32 Lab\nDigital & Analog Electronics Lab\nRobotics & PCB Fabrication Studio",
            "achievements": "Best Innovation Award at National Robotics League 2025\nCampus-Wide Smart Energy Monitoring Deployment\nIndustry Lab Sponsored by Semiconductor Forum",
            "image_url": "images/event_techfest.jpg",
            "contact_email": "electronics@crestview.edu",
            "contact_phone": "+91 20 2560 4444",
            "location_building": "Faraday Block, 2nd Floor",
            "student_count": 195,
            "established_year": 2002,
        },
        {
            "code": "COMM",
            "name": "Commerce & Management",
            "short_desc": "Financial analytics, business administration, entrepreneurship, and digital commerce.",
            "description": (
                "The Department of Commerce & Management nurtures future business leaders, analysts, and "
                "entrepreneurs with a curriculum that integrates accounting mastery, corporate finance, "
                "business law, marketing strategy, and modern digital tools."
            ),
            "vision": "To develop ethical, data-literate business leaders prepared for a dynamic global economy.",
            "mission": (
                "Combine financial literacy with digital acumen; promote startup incubation on campus; "
                "connect classroom case studies with real corporate mentors."
            ),
            "hod_name": "Dr. Priya Nair",
            "hod_email": "hod.comm@crestview.edu",
            "hod_qualification": "Ph.D. in Financial Management, MBA",
            "hod_message": "We empower students to read numbers with rigor and lead teams with empathy.",
            "courses_offered": "B.Com. (Accounting & Finance)\nBBA (Business Administration)\nM.Com. (E-Commerce & Analytics)\nCertificate in FinTech & Excel Modeling",
            "laboratories": "Finance & Tally ERP Simulation Lab\nEntrepreneurship & Incubation Cell",
            "achievements": "Top 10 Best Undergraduate Business Club (State Level)\n12 Student Startups Incubated Since 2022\nAnnual National Finance Conclave Host",
            "image_url": "images/facility_auditorium.jpg",
            "contact_email": "commerce@crestview.edu",
            "contact_phone": "+91 20 2560 4455",
            "location_building": "Heritage Hall, 1st & 2nd Floor",
            "student_count": 380,
            "established_year": 2000,
        },
    ]

    depts = {}
    for d in departments_data:
        dept = Department(slug=slugify(d["name"]), **d)
        db.session.add(dept)
        depts[d["code"]] = dept
    db.session.flush()

    # 2. Users (Demo Accounts)
    admin_user = User(
        username="admin",
        email="admin@crestview.edu",
        full_name="Dr. Siddharth Rao",
        role="admin",
        department_id=depts["CS"].id,
        roll_or_emp_id="ADM-001",
        phone="+91 20 2560 4401",
    )
    admin_user.set_password("Admin@123")

    faculty_user = User(
        username="faculty",
        email="ananya.deshmukh@crestview.edu",
        full_name="Dr. Ananya Deshmukh",
        role="faculty",
        department_id=depts["CS"].id,
        roll_or_emp_id="FAC-CS-101",
        phone="+91 20 2560 4411",
    )
    faculty_user.set_password("Faculty@123")

    student_user = User(
        username="student",
        email="aarav.sharma@crestview.edu",
        full_name="Aarav Sharma",
        role="student",
        department_id=depts["CS"].id,
        roll_or_emp_id="CS2024018",
        phone="+91 98220 11223",
    )
    student_user.set_password("Student@123")

    db.session.add_all([admin_user, faculty_user, student_user])
    db.session.flush()

    # 3. Faculty Directory
    faculty_data = [
        ("CS", "Dr. Ananya Deshmukh", "Professor & HOD", "Ph.D. (CS), IIT Bombay", "Artificial Intelligence, Machine Learning, NLP", 16, "ananya.deshmukh@crestview.edu", "+91 20 2560 4411", "TB-201", True, faculty_user.id),
        ("CS", "Prof. Rohan Patwardhan", "Associate Professor", "M.Tech. (Computer Engg.)", "Database Systems, Distributed Computing, Cloud", 12, "rohan.patwardhan@crestview.edu", "+91 20 2560 4412", "TB-204", False, None),
        ("CS", "Prof. Sneha Gokhale", "Assistant Professor", "M.Sc. (CS), NET", "Web Technologies, Cybersecurity, Python", 8, "sneha.gokhale@crestview.edu", "+91 20 2560 4413", "TB-208", False, None),
        ("CS", "Dr. Kabir Menon", "Associate Professor", "Ph.D. (Data Science)", "Computer Vision, Deep Learning, Statistics", 11, "kabir.menon@crestview.edu", "+91 20 2560 4414", "TB-302", False, None),
        ("MATH", "Dr. Rajesh Kulkarni", "Professor & HOD", "Ph.D. (Applied Math)", "Differential Equations, Numerical Methods", 19, "rajesh.kulkarni@crestview.edu", "+91 20 2560 4422", "EW-101", True, None),
        ("MATH", "Prof. Kavita Verma", "Assistant Professor", "M.Sc. (Statistics), SET", "Bayesian Inference, R Programming, Biostats", 9, "kavita.verma@crestview.edu", "+91 20 2560 4423", "EW-105", False, None),
        ("PHY", "Dr. Meera Iyer", "Professor & HOD", "Ph.D. (Physics)", "Condensed Matter, Photonics, Thin Films", 17, "meera.iyer@crestview.edu", "+91 20 2560 4433", "RB-002", True, None),
        ("PHY", "Prof. Arjun Chatterjee", "Assistant Professor", "M.Sc. (Physics), NET", "Quantum Mechanics, Astrophysics", 7, "arjun.chatterjee@crestview.edu", "+91 20 2560 4434", "RB-007", False, None),
        ("ELEC", "Dr. Vikram Joshi", "Professor & HOD", "Ph.D. (VLSI & Embedded)", "IoT Systems, ARM Architecture, Robotics", 15, "vikram.joshi@crestview.edu", "+91 20 2560 4444", "FB-201", True, None),
        ("COMM", "Dr. Priya Nair", "Professor & HOD", "Ph.D. (Finance), MBA", "Corporate Finance, FinTech, Business Analytics", 14, "priya.nair@crestview.edu", "+91 20 2560 4455", "HH-102", True, None),
    ]
    for code, name, desig, qual, spec, exp, email, phone, room, is_hod, uid in faculty_data:
        db.session.add(Faculty(
            department_id=depts[code].id,
            user_id=uid,
            name=name,
            designation=desig,
            qualification=qual,
            specialization=spec,
            experience_years=exp,
            email=email,
            phone=phone,
            office_room=room,
            is_hod=is_hod,
            bio=f"{name} specializes in {spec.lower()} and actively mentors undergraduate research and capstone projects.",
        ))

    # 4. Notices
    notices_data = [
        {
            "title": "Semester-End Examination Timetable Published (2026–27)",
            "category": "Examination",
            "dept": None,
            "author": admin_user,
            "publish_date": today - timedelta(days=1),
            "expiry_date": today + timedelta(days=45),
            "is_important": True,
            "content": (
                "The final timetable for the Winter Semester-End Examinations (B.Sc., B.Com., BBA, and M.Sc.) "
                "has been officially released by the Controller of Examinations.\n\n"
                "Key instructions for all students:\n"
                "1. Carry your valid College Identity Card and printed Hall Ticket to every session.\n"
                "2. Report to your assigned examination hall at least 20 minutes prior to the start time.\n"
                "3. Electronic gadgets, smartwatches, and programmable calculators are strictly prohibited.\n"
                "4. Practical examinations will be conducted department-wise one week prior to theory papers.\n\n"
                "Please review the attached circular or download the PDF summary from this notice."
            ),
            "generate_pdf": True,
        },
        {
            "title": "Merit Scholarship Applications Open for Academic Year 2026–27",
            "category": "General",
            "dept": None,
            "author": admin_user,
            "publish_date": today - timedelta(days=3),
            "expiry_date": today + timedelta(days=30),
            "is_important": True,
            "content": (
                "Applications are now invited for the Crestview Merit-Cum-Means Scholarship and the Alumni "
                "STEM Excellence Grant for eligible undergraduate and postgraduate students.\n\n"
                "Eligibility Criteria:\n"
                "• Minimum 75% aggregate marks (or 8.0 SGPA) in the previous academic year.\n"
                "• Attendance of at least 80% in theory and practical sessions.\n"
                "• Complete online submission along with income certificate (where applicable).\n\n"
                "Shortlisted candidates will be notified via the Smart Campus Notification Center."
            ),
            "generate_pdf": True,
        },
        {
            "title": "B.Sc. Computer Science Capstone Project Proposal Submission",
            "category": "Department",
            "dept": depts["CS"],
            "author": faculty_user,
            "publish_date": today - timedelta(days=4),
            "expiry_date": today + timedelta(days=20),
            "is_important": True,
            "content": (
                "Final-year B.Sc. Computer Science students must submit their capstone project synopsis "
                "(maximum 4 pages, PDF format) signed by their assigned faculty mentor.\n\n"
                "Synopsis should clearly outline:\n"
                "• Problem statement and objectives\n"
                "• Proposed architecture and technology stack\n"
                "• Database schema and security considerations\n"
                "• Weekly implementation milestones"
            ),
            "generate_pdf": False,
        },
        {
            "title": "Registration Open: InnovateX 2027 Annual Tech Fest & Hackathon",
            "category": "Events",
            "dept": depts["CS"],
            "author": faculty_user,
            "publish_date": today - timedelta(days=5),
            "expiry_date": today + timedelta(days=35),
            "is_important": False,
            "content": (
                "Teams of 2–4 students across all departments are invited to register for InnovateX 2027, "
                "featuring a 24-hour software hackathon, robotics showcase, UI/UX design sprint, and AI demo arena.\n\n"
                "Cash prizes worth ₹1,50,000, mentorship from industry engineers, and certificates of excellence "
                "await the winners. Visit the Events section for schedule details."
            ),
            "generate_pdf": False,
        },
        {
            "title": "Admissions Counseling Schedule for Postgraduate Programs",
            "category": "Admissions",
            "dept": None,
            "author": admin_user,
            "publish_date": today - timedelta(days=7),
            "expiry_date": today + timedelta(days=60),
            "is_important": False,
            "content": (
                "Prospective applicants for M.Sc. Computer Science, M.Sc. Applied Mathematics, M.Sc. Physics, "
                "and M.Com. programs are requested to attend document verification and counseling at the "
                "Admissions Office in the Administrative Block between 10:00 AM and 4:00 PM."
            ),
            "generate_pdf": False,
        },
        {
            "title": "Internal Assessment II Guidelines & Attendance Threshold",
            "category": "Academic",
            "dept": None,
            "author": admin_user,
            "publish_date": today - timedelta(days=9),
            "expiry_date": today + timedelta(days=25),
            "is_important": False,
            "content": (
                "Internal Assessment II carries 30 marks and consists of a written quiz, practical evaluation, "
                "and seminar presentation. Students with less than 75% attendance must meet their respective "
                "Head of Department before the assessment window opens."
            ),
            "generate_pdf": False,
        },
        {
            "title": "Extended Library Reading Hours During Exam Preparation",
            "category": "General",
            "dept": None,
            "author": admin_user,
            "publish_date": today - timedelta(days=11),
            "expiry_date": today + timedelta(days=40),
            "is_important": False,
            "content": (
                "The Central Library Reading Room and Digital Commons will remain open until 10:00 PM on "
                "weekdays and 8:00 PM on Saturdays throughout the upcoming examination preparation period. "
                "Group discussion pods may be booked at the circulation desk."
            ),
            "generate_pdf": False,
        },
        {
            "title": "Guest Lecture on Quantum Computing & Cryptography",
            "category": "Events",
            "dept": depts["PHY"],
            "author": admin_user,
            "publish_date": today - timedelta(days=13),
            "expiry_date": today + timedelta(days=15),
            "is_important": False,
            "content": (
                "The Departments of Physics and Computer Science jointly invite students and faculty to an "
                "interactive seminar by Dr. Arvind Natarajan on post-quantum cryptography and real-world "
                "quantum algorithms. Venue: Main Auditorium, Friday at 2:30 PM."
            ),
            "generate_pdf": False,
        },
    ]

    notice_objs = []
    for n in notices_data:
        notice = Notice(
            title=n["title"],
            slug=slugify(n["title"]),
            content=n["content"],
            category=n["category"],
            department_id=n["dept"].id if n["dept"] else None,
            author_id=n["author"].id,
            publish_date=n["publish_date"],
            expiry_date=n["expiry_date"],
            is_important=n["is_important"],
            views_count=24 + len(notice_objs) * 19,
        )
        db.session.add(notice)
        db.session.flush()
        if n["generate_pdf"]:
            pdf_buf = generate_notice_pdf(notice)
            fname = f"notice_{notice.id}_official.pdf"
            fpath = os.path.join(current_app.config["NOTICE_UPLOAD_FOLDER"], fname)
            with open(fpath, "wb") as f:
                f.write(pdf_buf.read())
            notice.attachment_filename = fname
            notice.attachment_original_name = f"{slugify(n['title'], 50)}.pdf"
        notice_objs.append(notice)

    # 5. Academic Calendar Events (anchored around current month for vivid display!)
    cal_data = [
        ("Winter Semester Commencement", "Semester Start", month_start - timedelta(days=52), None, "2026–27 Semester I", None, "Classes commence for all undergraduate and postgraduate programs."),
        ("Orientation & Campus Induction", "College Event", month_start - timedelta(days=49), month_start - timedelta(days=48), "2026–27 Semester I", None, "Welcome ceremony, club fair, and Smart Campus portal training for freshmen."),
        ("Internal Assessment I", "Internal Assessment", month_start - timedelta(days=20), month_start - timedelta(days=16), "2026–27 Semester I", None, "First continuous internal evaluation across all departments."),
        ("Python & Flask Web Workshop", "Workshop", month_start + timedelta(days=2), month_start + timedelta(days=3), "2026–27 Semester I", depts["CS"], "Two-day hands-on bootcamp covering full-stack web architecture."),
        ("Winter Break & National Holiday", "Holiday", month_start + timedelta(days=24), month_start + timedelta(days=24), "2026–27 Semester I", None, "College closed for official holiday observance."),
        ("Project Synopsis Submission Deadline", "Submission Deadline", today + timedelta(days=4), None, "2026–27 Semester I", depts["CS"], "Final deadline for submitting signed capstone proposals."),
        ("Guest Lecture: Post-Quantum Cryptography", "Workshop", today + timedelta(days=6), None, "2026–27 Semester I", depts["PHY"], "Interactive seminar held in the Main Auditorium."),
        ("Internal Assessment II", "Internal Assessment", today + timedelta(days=9), today + timedelta(days=12), "2026–27 Semester I", None, "Second internal evaluation including practical lab assessments."),
        ("Scholarship Application Deadline", "Submission Deadline", today + timedelta(days=18), None, "2026–27 Semester I", None, "Last date to submit verified scholarship documents."),
        ("Practical Laboratory Examinations", "Examination", today + timedelta(days=22), today + timedelta(days=26), "2026–27 Semester I", None, "Department-wise practical and viva-voce assessments."),
        ("Semester-End Theory Examinations", "Examination", today + timedelta(days=30), today + timedelta(days=40), "2026–27 Semester I", None, "University semester-end written examinations."),
        ("InnovateX 2027 Annual Tech Fest", "College Event", today + timedelta(days=46), today + timedelta(days=47), "2026–27 Semester I", depts["CS"], "Flagship hackathon, robotics arena, and startup showcase."),
        ("Republic Day Celebration", "Holiday", date(today.year + (1 if today.month == 12 else 0), 1, 26), None, "2026–27 Semester II", None, "Flag hoisting ceremony and cultural parade on the main lawn."),
        ("Semester I Conclusion & Result Prep", "Semester End", today + timedelta(days=52), None, "2026–27 Semester I", None, "Official conclusion of Semester I academic activities."),
    ]
    for title, etype, sdate, edate, term, dept, desc in cal_data:
        db.session.add(AcademicEvent(
            title=title,
            event_type=etype,
            start_date=sdate,
            end_date=edate,
            academic_term=term,
            department_id=dept.id if dept else None,
            created_by=admin_user.id,
            description=desc,
            color=AcademicEvent.TYPE_COLORS.get(etype, "#1d4ed8"),
        ))

    # 6. College Facilities
    facilities_data = [
        ("Central Library & Digital Commons", "Library", "Over 65,000 volumes, e-journals, quiet reading atrium, and collaborative study pods.",
         "Spanning three sunlit mezzanine levels under a glass skylight, the Central Library houses textbooks, rare reference collections, IEEE/Springer digital subscriptions, high-speed research terminals, and sound-insulated group study rooms.",
         "65,000+ Print Books & Journals\nIEEE, ACM & Springer E-Library Access\n280-Seat Air-Conditioned Reading Hall\nSelf-Service Kiosk & Book Bank\nDedicated Research Discussion Pods",
         "Mon–Sat: 8:00 AM – 8:30 PM (10:00 PM during exams)", "Knowledge Block, Ground–2nd Floor", "280 Readers", "Mrs. Vandana Deshpande", "images/facility_library.jpg", "bi-book-half"),
        ("Advanced Computer Laboratories", "Computer Lab", "Five networked computing labs with dual-monitor workstations, GPU nodes, and fiber internet.",
         "Our Computer Science and IT labs are engineered for serious software development, data science, and systems coursework. Every workstation runs dual-boot Linux/Windows environments with Docker, Python, VS Code, PostgreSQL, and cloud sandbox access.",
         "240 High-Spec Workstations\nDedicated GPU Server for AI/ML Labs\n1 Gbps Fiber Optic Redundant Network\nSmart Projectors & Acoustic Zones\nFull Power Backup & CCTV",
         "Mon–Sat: 8:30 AM – 6:30 PM", "Turing Block, 2nd & 3rd Floor", "60 Seats per Lab", "Mr. Sameer Kale", "images/dept_cs.jpg", "bi-pc-display"),
        ("Physics & Science Laboratories", "Science Lab", "Modern optics, electronics, and material science benches with precision instruments.",
         "Bright, safety-certified science laboratories give students hands-on mastery over experimental physics, laser optics, interferometry, circuit fabrication, and spectroscopic measurements.",
         "Optical Benches & He-Ne Lasers\nDigital Storage Oscilloscopes\nClean Fume Hoods & Safety Showers\nPrecision Microscopes & Balances\nInstrumentation Calibration Desk",
         "Mon–Fri: 9:00 AM – 5:30 PM", "Raman Science Block", "40 Students per Lab", "Dr. Meera Iyer", "images/dept_science.jpg", "bi-eyedropper"),
        ("Main Auditorium", "Auditorium", "600-seat timber-acoustic amphitheater for convocations, keynotes, and cultural galas.",
         "Designed with warm ribbed oak acoustic paneling, plush tiered seating, motorized projection screens, and theatrical stage lighting, the Main Auditorium hosts national conferences, guest lectures, and annual festivals.",
         "600 Tiered Cushioned Seats\n4K Laser Projection & Surround Audio\nGreen Rooms & Stage Lighting Rig\nWheelchair Accessible Seating\nLive-Streaming Broadcast Console",
         "Booking-based: 8:00 AM – 9:00 PM", "Central Courtyard Wing", "600 Seats", "Mr. Prasad Bhosale", "images/facility_auditorium.jpg", "bi-easel2"),
        ("Executive Seminar Halls", "Seminar Hall", "Three smart seminar rooms equipped for workshops, vivas, and industry talks.",
         "Intimate, media-ready halls tailored for department colloquia, placement pre-talk sessions, research defenses, and faculty development workshops.",
         "120-Seat Flexible Layout\nInteractive Digital Podium\nWireless Screen Sharing\nDedicated Audio Recording\nVideo Conferencing Suite",
         "Mon–Sat: 8:30 AM – 6:00 PM", "Turing & Heritage Blocks", "120 Seats Each", "Ms. Neha Kulkarni", "images/facility_auditorium.jpg", "bi-mic"),
        ("Smart Classrooms", "Classroom", "Ergonomic lecture rooms with interactive displays, Wi-Fi 6, and daylight architecture.",
         "Each lecture hall combines natural daylight, acoustic ceilings, comfortable tiered seating, and 75-inch interactive smart boards to keep every class engaging.",
         "Interactive Smart Panels\nCampus-Wide Wi-Fi 6\nLecture Capture Cameras\nErgonomic Tiered Desks\nCross-Ventilation & AC",
         "Mon–Sat: 8:00 AM – 6:00 PM", "All Academic Blocks", "75–100 Students", "Academic Affairs Office", "images/hero_campus.jpg", "bi-mortarboard"),
        ("Sports & Athletics Complex", "Sports", "Outdoor turf field, basketball & badminton courts, and indoor fitness center.",
         "Promoting holistic wellness, the campus sports complex features a football and cricket ground, synthetic basketball courts, indoor badminton hall, table tennis arena, and certified gym trainers.",
         "Multipurpose Turf Ground\nIndoor Badminton & TT Hall\n2 Floodlit Basketball Courts\nEquipped Student Gymnasium\nFirst-Aid & Coaching Room",
         "Daily: 6:00 AM – 8:30 PM", "East Campus Lawn", "500 Spectators", "Coach Arvind Pawar", "images/hero_campus.jpg", "bi-trophy"),
        ("Campus Canteen & Coffee Commons", "Canteen", "Hygienic student dining hall serving nutritious meals, snacks, and artisanal coffee.",
         "A vibrant social hub offering freshly prepared vegetarian and multi-cuisine meals, breakfast bowls, juices, and collaborative booth seating with charging ports.",
         "FSSAI Certified Hygiene Kitchen\nSubsidized Student Meal Plans\nOutdoor Courtyard Seating\nUPI / Cashless Counters\nPurified RO Drinking Water",
         "Mon–Sat: 7:30 AM – 7:30 PM", "Student Activity Plaza", "220 Diners", "Mr. Mahesh Shinde", "images/event_techfest.jpg", "bi-cup-hot"),
        ("Campus Infrastructure & Wi-Fi", "Infrastructure", "Solar-powered green campus with Wi-Fi 6, medical bay, parking, and 24x7 security.",
         "Crestview is a pedestrian-friendly, wheelchair-accessible campus running 65% of its daylight load on rooftop solar arrays, complete with rainwater harvesting, EV charging stations, medical clinic, and round-the-clock security.",
         "100% Wi-Fi 6 Campus Coverage\nRooftop Solar & Rainwater Harvesting\nHealth Center & Counselor\nDedicated Two/Four-Wheeler Parking\n24x7 Security & Helpdesk",
         "24x7 Campus Access (with ID)", "Entire Campus", "1,500+ Daily Students", "Estate & Facilities Office", "images/hero_campus.jpg", "bi-buildings"),
    ]
    for name, cat, sdesc, desc, amen, hours, loc, cap, contact, img, icon in facilities_data:
        db.session.add(Facility(
            name=name,
            slug=slugify(name),
            category=cat,
            short_desc=sdesc,
            description=desc,
            amenities=amen,
            operating_hours=hours,
            location=loc,
            capacity=cap,
            contact_person=contact,
            image_url=img,
            icon_class=icon,
        ))

    # 7. Student Resources (with genuine ReportLab PDF files!)
    res_dir = current_app.config["RESOURCE_UPLOAD_FOLDER"]
    resources_spec = [
        ("B.Sc. Computer Science Complete Syllabus (Sem I–VI)", "Syllabus", depts["CS"], "All Semesters", "CS-SYL-2026",
         "Official credit-based syllabus covering core programming, DBMS, OS, networking, web development, and AI electives.",
         [("Program Overview", ["Duration: 3 Years (6 Semesters) | Total Credits: 132", "Pattern: Choice Based Credit System (CBCS) with hands-on lab evaluations."]),
          ("Core Subjects by Semester", ["Sem I: Problem Solving with C, Discrete Mathematics, Digital Logic", "Sem II: Data Structures, Object-Oriented Programming (Python/Java), DBMS Basics", "Sem III: Operating Systems, Relational Database Design, Web Technologies", "Sem IV: Computer Networks, Software Engineering, Data Analytics", "Sem V: Artificial Intelligence, Cloud Computing, Cybersecurity Essentials", "Sem VI: Capstone Project, Compiler Concepts, Elective Seminar"])]),
        ("CS-301 Database Management Systems – Past Question Paper", "Question Paper", depts["CS"], "Semester III", "CS-301",
         "Previous year university semester-end question paper with mark distribution and ER diagram problems.",
         [("Instructions", ["Time: 3 Hours | Maximum Marks: 70", "Section A is compulsory. Attempt any 3 questions from Section B."]),
          ("Sample Questions", ["1. Explain ACID properties of transactions with suitable banking examples. [10 Marks]", "2. Normalize a given unnormalized college enrollment table up to BCNF. [15 Marks]", "3. Differentiate between B-Tree and Hash Indexing with query performance trade-offs. [10 Marks]", "4. Write SQL queries for joins, subqueries, and aggregate window functions. [15 Marks]"])]),
        ("Python & Flask Full-Stack Web Development Notes", "Study Material", depts["CS"], "Semester V", "CS-502",
         "Comprehensive lecture notes covering Flask routing, Jinja2 templates, SQLAlchemy ORM, authentication, and security.",
         [("Module 1: Flask Foundations", ["Application factory pattern, blueprints, configuration management, and request lifecycle.", "Handling query parameters, dynamic URL routes, and custom error handlers."]),
          ("Module 2: Database & Security", ["Defining relational models with foreign keys and cascading deletes.", "Password hashing with Werkzeug, CSRF protection via Flask-WTF, and role-based access control."])]),
        ("Data Structures & Algorithms Practical Manual", "Practical Manual", depts["CS"], "Semester II", "CS-204P",
         "Step-by-step lab assignments for linked lists, stacks, queues, binary search trees, sorting, and graphs.",
         [("Lab Assignment List", ["Exp 1: Implementation of Singly and Doubly Linked Lists with menu operations.", "Exp 2: Infix to Postfix conversion using Stack.", "Exp 3: Binary Search Tree traversals (Inorder, Preorder, Postorder).", "Exp 4: Shortest path calculation using Dijkstra's Algorithm.", "Exp 5: Performance benchmark of Quick Sort vs. Merge Sort."])]),
        ("Web Application Capstone Assignment Brief", "Assignment", depts["CS"], "Semester VI", "CS-605",
         "Grading rubric, deliverables checklist, and submission instructions for the final-year software engineering assignment.",
         [("Deliverables Checklist", ["1. Functional source code repository with README and requirements.txt.", "2. Relational database ER diagram and schema documentation.", "3. Automated test suite verifying authentication, CRUD, and search routes.", "4. 10-minute live demonstration with role-based walkthrough."])]),
        ("M.Sc. Mathematics Syllabus (CBCS 2026–27)", "Syllabus", depts["MATH"], "All Semesters", "MATH-SYL",
         "Core real analysis, abstract algebra, linear programming, and stochastic processes curriculum.",
         [("Core Tracks", ["Real & Complex Analysis, Topology, Functional Analysis", "Linear Algebra, Group Theory, Field Extensions", "Statistical Inference, Operations Research, Python/R Modeling"])]),
        ("Physics Lab: Laser Optics & Spectroscopy Manual", "Practical Manual", depts["PHY"], "Semester IV", "PHY-402P",
         "Experimental procedures, error analysis formulas, and observation table templates for optics labs.",
         [("Core Experiments", ["1. Determination of wavelength of He-Ne laser using diffraction grating.", "2. Michelson Interferometer precision calibration.", "3. Study of Planck's constant using photoelectric apparatus."])]),
        ("Revaluation & Bonafide Certificate Application Form", "Academic Form", None, "All Semesters", "FRM-01",
         "Official printable college form for examination revaluation, transcripts, and bonafide certificates.",
         [("Required Enclosures", ["• Copy of valid College ID card", "• Photocopy of latest marksheet / fee receipt", "• Submit completed form to Administrative Block Window #2 between 10:00 AM and 3:30 PM."])]),
        ("Crestview Scholarship & Financial Aid Guide 2026", "Scholarship", None, "All Semesters", "SCH-2026",
         "Complete eligibility criteria, award amounts, deadlines, and document checklist for college and state scholarships.",
         [("Available Scholarships", ["1. Crestview Merit Scholarship: 50% tuition waiver for top 5% rank holders.", "2. STEM Innovation Grant: ₹25,000/year for undergraduate research projects.", "3. Alumni Need-Cum-Merit Aid: Flexible fee support for deserving students."])]),
        ("B.Com. Financial Accounting Past Question Paper", "Question Paper", depts["COMM"], "Semester III", "COM-301",
         "University question paper featuring balance sheet adjustments, ratio analysis, and partnership accounts.",
         [("Examination Pattern", ["Section A: Objective & Conceptual Questions (20 Marks)", "Section B: Practical Accounting Problems (50 Marks)"])]),
    ]

    for title, cat, dept, sem, code, desc, sections in resources_spec:
        fname = f"res_{slugify(title, 45)}.pdf"
        fpath = os.path.join(res_dir, fname)
        dept_label = dept.name if dept else "All Departments"
        fsize = write_sample_resource_pdf(fpath, title, cat, dept_label, code, sem, sections)
        db.session.add(StudentResource(
            title=title,
            description=desc,
            category=cat,
            department_id=dept.id if dept else None,
            semester=sem,
            subject_code=code,
            file_filename=fname,
            file_original_name=fname,
            file_size=fsize,
            uploaded_by=faculty_user.id if dept == depts["CS"] else admin_user.id,
            download_count=18 + len(code) * 7,
        ))

    # Add 2 external educational link resources
    ext_links = [
        ("NPTEL – Free University Video Courses", "Educational Link", None, "All Semesters", "EXT-NPTEL",
         "Curated video lectures and certifications from IITs and IISc covering CS, Physics, Math, and Management.",
         "https://nptel.ac.in/"),
        ("MDN Web Docs – HTML, CSS & JavaScript Reference", "Educational Link", depts["CS"], "All Semesters", "EXT-MDN",
         "Authoritative open developer documentation for modern frontend web engineering and accessibility standards.",
         "https://developer.mozilla.org/"),
    ]
    for title, cat, dept, sem, code, desc, url in ext_links:
        db.session.add(StudentResource(
            title=title,
            description=desc,
            category=cat,
            department_id=dept.id if dept else None,
            semester=sem,
            subject_code=code,
            external_url=url,
            uploaded_by=admin_user.id,
            download_count=42,
        ))

    # 8. College Events
    events_data = [
        ("InnovateX 2027 – Annual Tech Fest & Hackathon", "Technical", today + timedelta(days=46), "9:00 AM – 6:00 PM", "Turing Block Atrium & Main Auditorium", "CS & Electronics Forum", depts["CS"], "upcoming", "images/event_techfest.jpg",
         "24-Hour Software & AI Hackathon\nAutonomous Line-Follower Robotics Arena\n₹1,50,000 Prize Pool & Mentorship\nLive Project Expo for Industry Recruiters", True,
         "InnovateX is Crestview's flagship inter-collegiate technology festival uniting coders, hardware builders, designers, and problem solvers for two electrifying days of creation and competition."),
        ("Spring Resonance – Cultural Festival", "Cultural", today + timedelta(days=62), "4:00 PM – 9:30 PM", "Open-Air Amphitheater & Main Lawn", "Student Cultural Council", None, "upcoming", "images/facility_auditorium.jpg",
         "Live Campus Band & Classical Music Nights\nTheater, Dance & Photography Showcases\nFood Village & Art Installations", True,
         "Celebrate creativity, diversity, and student talent across music, dance, drama, literature, and fine arts at Crestview's grand annual cultural fest."),
        ("Full-Stack Python & Flask Bootcamp", "Workshop", today + timedelta(days=2), "10:00 AM – 4:00 PM", "AI & Systems Lab, TB-205", "Department of Computer Science", depts["CS"], "upcoming", "images/dept_cs.jpg",
         "Build & Deploy a Complete Web Application\nDatabase Design with SQLAlchemy\nSecurity Best Practices & Authentication", True,
         "A hands-on two-day workshop tailored for B.Sc. CS students preparing their academic capstone projects and technical interviews."),
        ("Post-Quantum Cryptography Seminar", "Guest Lecture", today + timedelta(days=6), "2:30 PM – 4:30 PM", "Main Auditorium", "Physics & CS Joint Colloquium", depts["PHY"], "upcoming", "images/dept_science.jpg",
         "Keynote by Dr. Arvind Natarajan\nLive Q&A on Career Paths in Quantum Security\nParticipation Certificates", False,
         "Explore how modern encryption defends against quantum computing threats in this accessible interdisciplinary guest lecture."),
        ("Inter-Departmental Athletics Meet", "Sports", today + timedelta(days=28), "7:30 AM – 5:00 PM", "East Campus Sports Complex", "Sports & Athletics Committee", None, "upcoming", "images/hero_campus.jpg",
         "Track & Field Championship\nBasketball, Badminton & Chess Finals\nRolling Department Trophy", False,
         "Five departments compete in spirited athletics, team sports, and strategy games to claim the annual Crestview Championship Cup."),
        ("Annual Science & Optics Exhibition 2026", "Seminar", today - timedelta(days=25), "10:00 AM – 5:00 PM", "Raman Science Block", "Department of Physics", depts["PHY"], "completed", "images/dept_science.jpg",
         "45+ Working Student Prototypes Displayed\n1,200 Visiting High School & College Students\nBest Exhibit Award to Solar Tracker Team", False,
         "Our annual exhibition showcased student innovation in laser optics, renewable energy, IoT weather stations, and astrophysics."),
        ("Smart India Hackathon 2025 Victory Celebration", "Achievement", today - timedelta(days=40), "3:00 PM – 5:00 PM", "Main Auditorium", "Office of the Principal", depts["CS"], "completed", "images/event_techfest.jpg",
         "National First Place in EdTech Track\nFelicitation of 6-Member Student Team\nSeed Grant Awarded for Campus Rollout", False,
         "Crestview celebrates Team Nova's national victory for designing an accessible smart-campus navigation and learning platform."),
        ("Founders' Day & Alumni Homecoming 2026", "Celebration", today - timedelta(days=65), "11:00 AM – 6:00 PM", "Heritage Courtyard & Auditorium", "Alumni Association", None, "completed", "images/hero_campus.jpg",
         "250+ Alumni Returned Across 20 Batches\nNew Scholarship Endowment Announced\nCampus Heritage Walk & Gala Dinner", False,
         "Honoring 28 years of academic excellence with distinguished alumni talks, student performances, and endowment launches."),
    ]
    event_objs = []
    for title, cat, edate, etime, venue, org, dept, status, img, hl, feat, desc in events_data:
        ev = CollegeEvent(
            title=title,
            slug=slugify(title),
            category=cat,
            event_date=edate,
            event_time=etime,
            venue=venue,
            organizer=org,
            department_id=dept.id if dept else None,
            status=status,
            image_url=img,
            highlights=hl,
            is_featured=feat,
            description=desc,
            created_by=admin_user.id,
        )
        db.session.add(ev)
        event_objs.append(ev)
    db.session.flush()

    # 9. Event Gallery
    gallery_data = [
        (event_objs[0].id, "Hackathon Collaboration Arena", "Student teams building prototypes during last year's InnovateX sprint.", "Technical", "images/event_techfest.jpg"),
        (event_objs[5].id, "Precision Optics Lab Setup", "Physics students demonstrating laser interference experiments.", "Laboratories", "images/dept_science.jpg"),
        (None, "Golden Hour Across Central Lawn", "The sandstone-and-glass academic wing viewed from the main courtyard.", "Campus", "images/hero_campus.jpg"),
        (None, "Central Library Skylight Atrium", "A quiet afternoon in the three-level oak mezzanine reading hall.", "Campus", "images/facility_library.jpg"),
        (event_objs[1].id, "Main Auditorium Stage", "Timber-acoustic hall ready for keynote speakers and cultural evenings.", "Events", "images/facility_auditorium.jpg"),
        (event_objs[2].id, "AI & Computing Workstation Lab", "Students collaborating on full-stack web and machine learning systems.", "Laboratories", "images/dept_cs.jpg"),
    ]
    for ev_id, title, caption, cat, img in gallery_data:
        db.session.add(EventGallery(
            event_id=ev_id,
            title=title,
            caption=caption,
            category=cat,
            image_url=img,
            uploaded_by=admin_user.id,
        ))

    # 10. Notifications
    notifs = [
        ("New Exam Timetable Published", "Semester-End Examination timetable for 2026–27 is now live with downloadable PDF.", "exam", "/notices"),
        ("Scholarship Window Open", "Apply for the Crestview Merit-Cum-Means Scholarship before the deadline.", "announcement", "/notices"),
        ("New Study Material Uploaded", "Python & Flask Full-Stack Web Development Notes added to CS resources.", "resource", "/resources"),
        ("Academic Calendar Updated", "Practical exam and Internal Assessment II dates have been scheduled.", "calendar", "/calendar"),
        ("InnovateX 2027 Registration Live", "Form teams of 2–4 and register for the flagship 24-hour hackathon.", "event", "/events"),
        ("Extended Library Hours", "Central Library reading hall now stays open until 10:00 PM on weekdays.", "notice", "/facilities"),
    ]
    for title, msg, ntype, link in notifs:
        db.session.add(Notification(title=title, message=msg, notif_type=ntype, link_url=link))

    # 11. Activity Logs
    logs = [
        (admin_user.id, "SYSTEM_INIT", "System", None, "Smart Campus database initialized with demo academic records."),
        (admin_user.id, "PUBLISHED_NOTICE", "Notice", notice_objs[0].id, f"Published: {notice_objs[0].title}"),
        (faculty_user.id, "UPLOADED_RESOURCE", "Resource", None, "Uploaded CS-502 Python & Flask Web Development Notes PDF."),
        (admin_user.id, "UPDATED_CALENDAR", "AcademicEvent", None, "Scheduled Semester-End Examinations & Practical dates."),
        (faculty_user.id, "ADDED_EVENT", "CollegeEvent", event_objs[0].id, f"Created event: {event_objs[0].title}"),
    ]
    for uid, action, etype, eid, details in logs:
        db.session.add(ActivityLog(user_id=uid, action=action, entity_type=etype, entity_id=eid, details=details, ip_address="127.0.0.1"))

    db.session.commit()
    return True
