# db.py — SQLite schema, connection helpers, and demo seed data for hsb1.

import sqlite3
import os
from datetime import datetime, timedelta
import bcrypt

DB_PATH = os.path.join(os.path.dirname(__file__), "data", "hsb1.db")


def get_conn():
    """Return a SQLite connection with row access by column name."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Create all tables if they don't exist."""
    conn = get_conn()
    c = conn.cursor()

    c.executescript(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            name TEXT NOT NULL,
            roll_no TEXT,
            program TEXT,
            role TEXT DEFAULT 'student'      -- 'student' or 'admin'
        );

        CREATE TABLE IF NOT EXISTS access_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            location TEXT,
            ts TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id)
        );

        CREATE TABLE IF NOT EXISTS timetable (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            day TEXT NOT NULL,
            start TEXT NOT NULL,
            end TEXT NOT NULL,
            subject TEXT NOT NULL,
            room TEXT,
            faculty TEXT,
            FOREIGN KEY(user_id) REFERENCES users(id)
        );

        CREATE TABLE IF NOT EXISTS mess_menu (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            day TEXT NOT NULL,
            meal TEXT NOT NULL,            -- Breakfast/Lunch/Snacks/Dinner
            items TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS meal_ratings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            day TEXT NOT NULL,
            meal TEXT NOT NULL,
            rating INTEGER NOT NULL,
            ts TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS rooms (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            capacity INTEGER NOT NULL
        );

        CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            room TEXT NOT NULL,
            date TEXT NOT NULL,
            slot TEXT NOT NULL,            -- e.g. "10:00-11:00"
            purpose TEXT,
            UNIQUE(room, date, slot),
            FOREIGN KEY(user_id) REFERENCES users(id)
        );

        CREATE TABLE IF NOT EXISTS notices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            body TEXT NOT NULL,
            category TEXT NOT NULL,        -- Academic/Event/Urgent/General
            posted_by TEXT,
            ts TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS food_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            price REAL NOT NULL,
            prep_min INTEGER NOT NULL
        );

        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            item TEXT NOT NULL,
            price REAL NOT NULL,
            pickup_slot TEXT NOT NULL,
            status TEXT DEFAULT 'Placed',  -- Placed/Ready/Collected
            ts TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id)
        );

        CREATE TABLE IF NOT EXISTS failures (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            category TEXT NOT NULL,
            title TEXT NOT NULL,
            what_happened TEXT,
            lesson TEXT NOT NULL,
            tags TEXT,
            date TEXT NOT NULL,
            shareable INTEGER DEFAULT 0,
            FOREIGN KEY(user_id) REFERENCES users(id)
        );
        """
    )
    conn.commit()
    conn.close()


def _hash(pw: str) -> str:
    return bcrypt.hashpw(pw.encode(), bcrypt.gensalt()).decode()


def seed():
    """Insert a demo student + admin and sample data if the DB is empty."""
    conn = get_conn()
    c = conn.cursor()

    # Only seed once
    if c.execute("SELECT COUNT(*) FROM users").fetchone()[0] > 0:
        conn.close()
        return

    # --- users ---
    c.execute(
        "INSERT INTO users (username, password_hash, name, roll_no, program, role) VALUES (?,?,?,?,?,?)",
        ("demo", _hash("demo123"), "Naman Sondhi", "HSB-2025-014", "MBA (Core)", "student"),
    )
    student_id = c.lastrowid
    c.execute(
        "INSERT INTO users (username, password_hash, name, roll_no, program, role) VALUES (?,?,?,?,?,?)",
        ("admin", _hash("admin123"), "Campus Office", "ADMIN-001", "Administration", "admin"),
    )

    # --- timetable (Mon-Fri) ---
    tt = [
        ("Monday", "09:00", "10:30", "Marketing Management", "A-201", "Prof. Rao"),
        ("Monday", "11:00", "12:30", "Financial Accounting", "A-202", "Prof. Iyer"),
        ("Tuesday", "09:00", "10:30", "Operations", "B-105", "Prof. Nair"),
        ("Wednesday", "10:00", "11:30", "Strategy", "A-201", "Prof. Menon"),
        ("Thursday", "09:00", "10:30", "Business Analytics", "Lab-3", "Prof. Kapoor"),
        ("Friday", "11:00", "12:30", "Organizational Behaviour", "A-203", "Prof. Das"),
    ]
    for day, s, e, sub, room, fac in tt:
        c.execute(
            "INSERT INTO timetable (user_id, day, start, end, subject, room, faculty) VALUES (?,?,?,?,?,?,?)",
            (student_id, day, s, e, sub, room, fac),
        )

    # --- mess menu ---
    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    sample = {
        "Breakfast": "Poha, Boiled Eggs, Tea/Coffee, Fruit",
        "Lunch": "Rajma, Rice, Roti, Salad, Curd",
        "Snacks": "Samosa, Masala Chai",
        "Dinner": "Paneer Butter Masala, Jeera Rice, Roti, Gulab Jamun",
    }
    for d in days:
        for meal, items in sample.items():
            c.execute(
                "INSERT INTO mess_menu (day, meal, items) VALUES (?,?,?)", (d, meal, items)
            )

    # --- rooms ---
    for i in range(1, 7):
        c.execute("INSERT INTO rooms (name, capacity) VALUES (?,?)", (f"SR-{i}", 4 + i))

    # --- notices ---
    now = datetime.now()
    notices = [
        ("Mid-term schedule released", "Mid-terms begin next Monday. Check the portal for seating.", "Academic", "Exam Cell", now - timedelta(hours=2)),
        ("Guest lecture: Product Strategy", "Industry talk on Fri 4 PM in the auditorium.", "Event", "Placement Cell", now - timedelta(hours=20)),
        ("Water supply maintenance", "Hostel water supply off 2-4 PM today.", "Urgent", "Estate Office", now - timedelta(minutes=30)),
        ("Library extended hours", "Library open till midnight during exams.", "General", "Library", now - timedelta(days=1)),
    ]
    for t, b, cat, by, ts in notices:
        c.execute(
            "INSERT INTO notices (title, body, category, posted_by, ts) VALUES (?,?,?,?,?)",
            (t, b, cat, by, ts.isoformat()),
        )

    # --- food items ---
    foods = [
        ("Veg Sandwich", 40, 5),
        ("Masala Dosa", 60, 8),
        ("Cold Coffee", 50, 3),
        ("Paneer Roll", 70, 7),
        ("Fruit Bowl", 45, 2),
    ]
    for n, p, prep in foods:
        c.execute("INSERT INTO food_items (name, price, prep_min) VALUES (?,?,?)", (n, p, prep))

    # --- a couple of seed failures for the demo student ---
    seed_failures = [
        ("Rejected Internship", "Rejected from a summer PM internship",
         "Got to the final round, fumbled the case.", "Practiced 20 cases before my next round.",
         "case-solving, structuring", (now - timedelta(days=300)).date().isoformat(), 1),
        ("Failed Interview", "Bombed a consulting interview",
         "Froze on a guesstimate.", "Learned to think out loud and buy time calmly.",
         "communication, poise", (now - timedelta(days=120)).date().isoformat(), 1),
    ]
    for cat, title, what, lesson, tags, date, share in seed_failures:
        c.execute(
            "INSERT INTO failures (user_id, category, title, what_happened, lesson, tags, date, shareable) VALUES (?,?,?,?,?,?,?,?)",
            (student_id, cat, title, what, lesson, tags, date, share),
        )

    conn.commit()
    conn.close()


def setup():
    """Convenience: init + seed. Call once on app start."""
    init_db()
    seed()
