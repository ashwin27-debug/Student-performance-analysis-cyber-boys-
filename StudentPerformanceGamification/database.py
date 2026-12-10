import sqlite3
import hashlib
import secrets
from pathlib import Path
from datetime import date, datetime

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
DATA_DIR.mkdir(exist_ok=True)
DB_PATH = DATA_DIR / "student_performance.db"

def connect():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    return con

def hash_password(password, salt=None):
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 180_000).hex()
    return f"{salt}${digest}"

def verify_password(password, stored):
    try:
        salt, digest = stored.split("$", 1)
        return secrets.compare_digest(hash_password(password, salt).split("$", 1)[1], digest)
    except (ValueError, AttributeError):
        return False

def init_db():
    with connect() as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('admin','student')),
            full_name TEXT NOT NULL,
            email TEXT,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS subjects(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            code TEXT UNIQUE NOT NULL,
            description TEXT DEFAULT ''
        );
        CREATE TABLE IF NOT EXISTS assessments(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            subject_id INTEGER NOT NULL REFERENCES subjects(id),
            title TEXT NOT NULL,
            assessment_date TEXT NOT NULL,
            score REAL NOT NULL CHECK(score >= 0),
            max_score REAL NOT NULL CHECK(max_score > 0),
            remarks TEXT DEFAULT ''
        );
        CREATE TABLE IF NOT EXISTS attendance(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            subject_id INTEGER NOT NULL REFERENCES subjects(id),
            attendance_date TEXT NOT NULL,
            status TEXT NOT NULL CHECK(status IN ('Present','Absent','Late')),
            UNIQUE(student_id, subject_id, attendance_date)
        );
        CREATE TABLE IF NOT EXISTS quizzes(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            subject_id INTEGER REFERENCES subjects(id),
            description TEXT DEFAULT '',
            active INTEGER NOT NULL DEFAULT 1
        );
        CREATE TABLE IF NOT EXISTS questions(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            quiz_id INTEGER NOT NULL REFERENCES quizzes(id) ON DELETE CASCADE,
            question TEXT NOT NULL,
            option_a TEXT NOT NULL,
            option_b TEXT NOT NULL,
            option_c TEXT NOT NULL,
            option_d TEXT NOT NULL,
            correct_option TEXT NOT NULL CHECK(correct_option IN ('A','B','C','D')),
            explanation TEXT DEFAULT ''
        );
        CREATE TABLE IF NOT EXISTS quiz_attempts(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            quiz_id INTEGER NOT NULL REFERENCES quizzes(id),
            score INTEGER NOT NULL,
            total INTEGER NOT NULL,
            attempted_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS xp_transactions(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            points INTEGER NOT NULL,
            reason TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS badges(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            description TEXT NOT NULL,
            icon TEXT NOT NULL,
            xp_required INTEGER NOT NULL DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS student_badges(
            student_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            badge_id INTEGER NOT NULL REFERENCES badges(id) ON DELETE CASCADE,
            earned_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY(student_id, badge_id)
        );
        """)
        # Seed account, subjects, badges and sample learning content once.
        if not con.execute("SELECT 1 FROM users WHERE username='admin'").fetchone():
            con.execute("INSERT INTO users(username,password_hash,role,full_name,email) VALUES(?,?,?,?,?)",
                        ("admin", hash_password("Admin@123"), "admin", "System Administrator", "admin@example.com"))
        if con.execute("SELECT COUNT(*) FROM subjects").fetchone()[0] == 0:
            con.executemany("INSERT INTO subjects(name,code,description) VALUES(?,?,?)", [
                ("Mathematics","MAT101","Mathematical reasoning and problem solving"),
                ("Science","SCI101","Scientific concepts and experiments"),
                ("Computer Science","CSC101","Computing and programming fundamentals"),
                ("English","ENG101","Language and communication")
            ])
        if con.execute("SELECT COUNT(*) FROM badges").fetchone()[0] == 0:
            con.executemany("INSERT INTO badges(name,description,icon,xp_required) VALUES(?,?,?,?)", [
                ("First Steps","Earn your first 10 XP","🌱",10),
                ("Rising Star","Reach 100 XP","⭐",100),
                ("Knowledge Seeker","Reach 250 XP","📚",250),
                ("Learning Champion","Reach 500 XP","🏆",500),
                ("Elite Scholar","Reach 1000 XP","👑",1000)
            ])
        if con.execute("SELECT COUNT(*) FROM quizzes").fetchone()[0] == 0:
            sid = con.execute("SELECT id FROM subjects WHERE code='CSC101'").fetchone()[0]
            qid = con.execute("INSERT INTO quizzes(title,subject_id,description) VALUES(?,?,?)",
                              ("Python Fundamentals", sid, "A short introduction to Python basics")).lastrowid
            con.executemany("""INSERT INTO questions
                (quiz_id,question,option_a,option_b,option_c,option_d,correct_option,explanation)
                VALUES(?,?,?,?,?,?,?,?)""", [
                (qid,"Which keyword defines a function in Python?","func","def","function","define","B","The def keyword defines a function."),
                (qid,"Which type stores True or False?","str","int","bool","list","C","bool represents Boolean values."),
                (qid,"What is the result of 3 ** 2?","6","8","9","Error","C","The ** operator raises a number to a power."),
                (qid,"Which collection is ordered and mutable?","tuple","list","set","frozenset","B","Lists are ordered and mutable.")
            ])
        # Add demo students if no student accounts exist.
        if con.execute("SELECT COUNT(*) FROM users WHERE role='student'").fetchone()[0] == 0:
            demo = [
                ("student1","Student@123","Aarav Kumar","aarav@example.com"),
                ("student2","Student@123","Diya Sharma","diya@example.com"),
                ("student3","Student@123","Kabir Patel","kabir@example.com")
            ]
            for username, password, name, email in demo:
                con.execute("INSERT INTO users(username,password_hash,role,full_name,email) VALUES(?,?,?,?,?)",
                            (username, hash_password(password), "student", name, email))
            students = con.execute("SELECT id FROM users WHERE role='student'").fetchall()
            subjects = con.execute("SELECT id FROM subjects").fetchall()
            today = date.today().isoformat()
            for idx, student in enumerate(students):
                for j, subject in enumerate(subjects):
                    score = 68 + ((idx * 7 + j * 5) % 29)
                    con.execute("""INSERT INTO assessments
                        (student_id,subject_id,title,assessment_date,score,max_score,remarks)
                        VALUES(?,?,?,?,?,?,?)""",
                        (student["id"], subject["id"], "Unit Test", today, score, 100, "Demo record"))
                    con.execute("""INSERT OR IGNORE INTO attendance
                        (student_id,subject_id,attendance_date,status) VALUES(?,?,?,?)""",
                        (student["id"], subject["id"], today, "Present" if (idx+j)%4 else "Late"))

def authenticate(username, password):
    with connect() as con:
        row = con.execute("SELECT * FROM users WHERE username=?", (username.strip(),)).fetchone()
        if row and verify_password(password, row["password_hash"]):
            return dict(row)
    return None
