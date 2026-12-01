import sqlite3
from pathlib import Path
from datetime import datetime

DB_PATH = Path("data/incidents.db")

def save_incident(status, severity, issues, recommendation):
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS incidents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT,
                status TEXT,
                severity TEXT,
                issues TEXT,
                recommendation TEXT
            )
        """)

        conn.execute(
            "INSERT INTO incidents VALUES (NULL, ?, ?, ?, ?, ?)",
            (datetime.now().isoformat(timespec="seconds"),
             status, severity, "; ".join(issues), recommendation)
        )

def get_incidents(limit=100):
    if not DB_PATH.exists():
        return []

    with sqlite3.connect(DB_PATH) as conn:
        rows = conn.execute(
            "SELECT * FROM incidents ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()

    return rows
