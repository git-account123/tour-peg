import os, sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS tours(id INTEGER PRIMARY KEY, title TEXT, date TEXT, time TEXT,
 meeting_point TEXT, price INTEGER, capacity INTEGER, guide TEXT, driver TEXT, notes TEXT DEFAULT '');
CREATE TABLE IF NOT EXISTS tickets(code TEXT PRIMARY KEY, tour_id INTEGER, name TEXT,
 phone TEXT, qty INTEGER, status TEXT DEFAULT 'reserved');
"""

def connect():
    # SQLite is for local development. Use persistent storage when deployed.
    con = sqlite3.connect(os.getenv("DB_PATH", "tours.db"), isolation_level=None)
    con.row_factory = sqlite3.Row
    con.executescript(SCHEMA)
    return con
