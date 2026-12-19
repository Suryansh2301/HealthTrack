"""SQLite persistence for symptom logs (parameterised queries only)."""
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone

SCHEMA = """
CREATE TABLE IF NOT EXISTS symptom_logs (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id  INTEGER NOT NULL,
    description TEXT    NOT NULL CHECK (length(trim(description)) > 0),
    severity    INTEGER NOT NULL CHECK (severity BETWEEN 1 AND 10),
    timestamp   TEXT    NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_patient_ts ON symptom_logs (patient_id, timestamp);
"""


def to_utc_iso(ts: datetime | None = None) -> str:
    """Fixed-width UTC ISO string, so lexicographic order == chronological order."""
    ts = ts or datetime.now(timezone.utc)
    if ts.tzinfo is None:
        ts = ts.replace(tzinfo=timezone.utc)
    return ts.astimezone(timezone.utc).isoformat(timespec="microseconds")


class SymptomRepository:
    def __init__(self, db_path: str):
        self.db_path = db_path
        with self._conn() as conn:
            conn.executescript(SCHEMA)

    @contextmanager
    def _conn(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            with conn:  # commit / rollback
                yield conn
        finally:
            conn.close()



    def add(self, patient_id: int, description: str, severity: int,timestamp: datetime | None = None) -> dict:

        ts = to_utc_iso(timestamp)
        with self._conn() as conn:

            cur = conn.execute(
                "INSERT INTO symptom_logs (patient_id, description, severity, timestamp) "
                "VALUES (?, ?, ?, ?)",
                (patient_id, description, severity, ts),
            )

            row = conn.execute(
                "SELECT * FROM symptom_logs WHERE id = ?", (cur.lastrowid,)
            ).fetchone()

        return dict(row)
    

    def list_for_patient(self, patient_id: int) -> list[dict]:

        with self._conn() as conn:

            rows = conn.execute("SELECT * FROM symptom_logs WHERE patient_id = ? "
                                "ORDER BY timestamp ASC, id ASC",
                                (patient_id,)).fetchall()
            
        return [dict(r) for r in rows]

    def daily_average(self, patient_id: int, days: int = 30,now: datetime | None = None) -> list[dict]:

        now = now or datetime.now(timezone.utc)
        cutoff = to_utc_iso(now - timedelta(days=days))

        with self._conn() as conn:
            rows = conn.execute(
                "SELECT substr(timestamp, 1, 10) AS date, "
                "       AVG(severity) AS average_severity, COUNT(*) AS count "
                "FROM symptom_logs WHERE patient_id = ? AND timestamp >= ? "
                "GROUP BY date ORDER BY date ASC",
                (patient_id, cutoff),
            ).fetchall()


        return [
            {"date": r["date"], 
            "average_severity": round(r["average_severity"], 2),
            "count": r["count"]
            }
            for r in rows
        ]
