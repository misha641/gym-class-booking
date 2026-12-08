"""Domain rules and SQLite storage for Book a Class."""
import sqlite3
from contextlib import closing
from datetime import datetime, timezone, timedelta


class Refused(ValueError):
    pass


def next_status(current, event, now, start, end):
    if current is None and event == "book" and now < start:
        return "Confirmed"
    if current == "Confirmed":
        if event == "cancel" and now < start:
            return "Cancelled"
        if event == "markPresent" and now >= end:
            return "Attended"
        if event == "markAbsent" and now >= end:
            return "NoShow"
    raise Refused("Перехід заборонено")


def connect(path):
    db = sqlite3.connect(path, timeout=5)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    return db


def setup(path):
    with closing(connect(path)) as db, db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS members(id INTEGER PRIMARY KEY, full_name TEXT NOT NULL, email TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS coaches(id INTEGER PRIMARY KEY, full_name TEXT, email TEXT, specialty TEXT);
        CREATE TABLE IF NOT EXISTS class_types(id INTEGER PRIMARY KEY, name TEXT, duration_minutes INTEGER NOT NULL, difficulty TEXT);
        CREATE TABLE IF NOT EXISTS class_sessions(id INTEGER PRIMARY KEY, class_type_id INTEGER NOT NULL REFERENCES class_types,
            coach_id INTEGER NOT NULL REFERENCES coaches, starts_at TEXT NOT NULL, capacity INTEGER NOT NULL CHECK(capacity>0), location TEXT);
        CREATE TABLE IF NOT EXISTS bookings(id INTEGER PRIMARY KEY, member_id INTEGER NOT NULL REFERENCES members,
            class_session_id INTEGER NOT NULL REFERENCES class_sessions, created_at TEXT NOT NULL, cancelled_at TEXT,
            status TEXT NOT NULL CHECK(status IN ('Confirmed','Cancelled','Attended','NoShow')));
        CREATE UNIQUE INDEX IF NOT EXISTS one_active ON bookings(member_id,class_session_id) WHERE status='Confirmed';
        """)
        db.executemany("INSERT OR IGNORE INTO members VALUES(?,?,?)",
                       [(1,"Member A","a@example.invalid"),(2,"Member B","b@example.invalid")])
        db.execute("INSERT OR IGNORE INTO coaches VALUES(1,'Coach A','coach@example.invalid','Boxing')")
        db.execute("INSERT OR IGNORE INTO class_types VALUES(1,'Boxing',60,'Beginner')")
        tomorrow = datetime.now(timezone.utc) + timedelta(days=1)
        db.execute("INSERT OR IGNORE INTO class_sessions VALUES(1,1,1,?,1,'Hall 1')",(tomorrow.isoformat(),))


def book(path, member_id, session_id):
    with closing(connect(path)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        session = db.execute("SELECT starts_at,capacity,duration_minutes FROM class_sessions JOIN class_types ON class_types.id=class_sessions.class_type_id WHERE class_sessions.id=?", (session_id,)).fetchone()
        if not session or not db.execute("SELECT 1 FROM members WHERE id=?", (member_id,)).fetchone():
            raise LookupError("Учасника або заняття не знайдено")
        now = datetime.now(timezone.utc)
        start = datetime.fromisoformat(session["starts_at"])
        status = next_status(None, "book", now, start, start + timedelta(minutes=session["duration_minutes"]))
        active = " FROM bookings WHERE class_session_id=? AND status='Confirmed'"
        if db.execute("SELECT 1"+active+" AND member_id=?", (session_id,member_id)).fetchone():
            raise Refused("Ви вже записані")
        if db.execute("SELECT COUNT(*)"+active, (session_id,)).fetchone()[0] >= session["capacity"]:
            raise Refused("Група заповнена")
        result = db.execute("INSERT INTO bookings(member_id,class_session_id,created_at,status) VALUES(?,?,?,?)",
                            (member_id,session_id,now.isoformat(),status))
        return {"id": result.lastrowid, "status": status}
