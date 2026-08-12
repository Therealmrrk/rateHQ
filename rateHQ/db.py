"""
Storage layer — SQLite by default (zero setup).
To swap to Supabase later: replace the three functions below with
supabase-py calls against a `rates` table with the same columns.
Nothing else in the project needs to change.
"""

import sqlite3
from datetime import datetime, timezone
from pathlib import Path

DB_PATH = Path(__file__).parent / "data" / "rates.db"


def init_db():
    DB_PATH.parent.mkdir(exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS rates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pair TEXT NOT NULL,        -- e.g. "NGN_XOF"
            rate REAL NOT NULL,        -- units of quote currency per 1 base
            source TEXT NOT NULL,      -- e.g. "abokifx+peg", "manual"
            timestamp TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


def save_rate(pair: str, rate: float, source: str):
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        "INSERT INTO rates (pair, rate, source, timestamp) VALUES (?, ?, ?, ?)",
        (pair.upper(), rate, source, datetime.now(timezone.utc).isoformat()),
    )
    conn.commit()
    conn.close()


def get_latest_rate(pair: str):
    conn = sqlite3.connect(DB_PATH)
    row = conn.execute(
        "SELECT rate, source, timestamp FROM rates WHERE pair = ? ORDER BY timestamp DESC LIMIT 1",
        (pair.upper(),),
    ).fetchone()
    conn.close()
    if row is None:
        return None
    return {"rate": row[0], "source": row[1], "timestamp": row[2]}


if __name__ == "__main__":
    init_db()
    print(f"DB ready at {DB_PATH}")
