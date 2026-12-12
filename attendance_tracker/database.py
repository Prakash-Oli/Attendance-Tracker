"""SQLite persistence, schema management, and analytics queries."""

from __future__ import annotations

import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

from .models import (
    AnalyticsSummary,
    AttendanceRecord,
    AttendanceStatus,
    DEFAULT_SUBJECTS,
    RosterEntry,
    Student,
    StudentStat,
    SubjectStat,
)

VALID_STATUSES = {status.value for status in AttendanceStatus}


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class AttendanceDatabase:
    """Manages SQLite storage for students and attendance records."""

    def __init__(self, db_path: str | Path = "attendance_system.db") -> None:
        self.db_path = Path(db_path)
        self.init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    def check_integrity(self) -> bool:
        """Verify SQLite database structural integrity."""
        with self._connect() as conn:
            row = conn.execute("PRAGMA integrity_check").fetchone()
            return bool(row and str(row[0]).lower() == "ok")

    def backup_to(self, destination: str | Path) -> Path:
        """Create a consistent snapshot backup of the SQLite database."""
        dest_path = Path(destination)
        dest_path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as source_conn:
            with sqlite3.connect(dest_path) as dest_conn:
                source_conn.backup(dest_conn)
        return dest_path

    def init_schema(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS students (
                    roll_no INTEGER PRIMARY KEY,
                    name TEXT UNIQUE NOT NULL,
                    created_at TEXT NOT NULL DEFAULT ''
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS attendance (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date TEXT NOT NULL,
                    subject TEXT NOT NULL,
                    roll_no INTEGER NOT NULL,
                    status TEXT NOT NULL CHECK(status IN ('PRESENT', 'ABSENT', 'LATE')),
                    notes TEXT NOT NULL DEFAULT '',
                    updated_at TEXT NOT NULL DEFAULT '',
                    UNIQUE(date, subject, roll_no),
                    FOREIGN KEY(roll_no) REFERENCES students(roll_no) ON DELETE CASCADE
                )
                """
            )
            cols = {
                str(r["name"])
                for r in conn.execute("PRAGMA table_info(attendance)").fetchall()
            }
            if "notes" not in cols:
                conn.execute(
                    "ALTER TABLE attendance ADD COLUMN notes TEXT NOT NULL DEFAULT ''"
                )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_attendance_date_subject ON attendance(date, subject)"
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS subjects (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT UNIQUE NOT NULL,
                    created_at TEXT NOT NULL DEFAULT ''
                )
                """
            )
            now = _utc_now_iso()
            for subject_name in DEFAULT_SUBJECTS:
                conn.execute(
                    "INSERT OR IGNORE INTO subjects (name, created_at) VALUES (?, ?)",
                    (subject_name, now),
                )

    def list_subjects(self) -> list[str]:
        with self._connect() as conn:
            rows = conn.execute("SELECT name FROM subjects ORDER BY id ASC").fetchall()
        return [str(r["name"]) for r in rows]

    def add_subject(self, name: str) -> str:
        cleaned = name.strip()
        if not cleaned:
            raise ValueError("Subject name cannot be empty.")
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO subjects (name, created_at) VALUES (?, ?)",
                (cleaned, _utc_now_iso()),
            )
        return cleaned

    def delete_subject(self, name: str) -> bool:
        with self._connect() as conn:
            cur = conn.execute("DELETE FROM subjects WHERE name = ?", (name.strip(),))
            return cur.rowcount > 0

    def import_students_from_file(self, file_path: str | Path) -> dict[str, int]:
        path = Path(file_path)
        if not path.exists():
            return {"imported": 0, "total": self.count_students()}

        names = [
            line.strip()
            for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        if not names:
            return {"imported": 0, "total": self.count_students()}

        now = _utc_now_iso()
        imported = 0
        with self._connect() as conn:
            row = conn.execute("SELECT COALESCE(MAX(roll_no), 0) AS max_roll FROM students").fetchone()
            next_roll = int(row["max_roll"]) + 1
            for name in names:
                existing = conn.execute(
                    "SELECT 1 FROM students WHERE LOWER(name) = LOWER(?)", (name,)
                ).fetchone()
                if existing:
                    continue
                conn.execute(
                    "INSERT INTO students (roll_no, name, created_at) VALUES (?, ?, ?)",
                    (next_roll, name, now),
                )
                next_roll += 1
                imported += 1

        return {"imported": imported, "total": self.count_students()}

    def count_students(self) -> int:
        with self._connect() as conn:
            row = conn.execute("SELECT COUNT(*) AS cnt FROM students").fetchone()
            return int(row["cnt"])

    def list_students(self, search: str = "") -> list[Student]:
        term = search.strip()
        with self._connect() as conn:
            if term:
                like = f"%{term}%"
                rows = conn.execute(
                    """
                    SELECT roll_no, name
                    FROM students
                    WHERE LOWER(name) LIKE LOWER(?) OR CAST(roll_no AS TEXT) LIKE ?
                    ORDER BY roll_no ASC
                    """,
                    (like, like),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT roll_no, name FROM students ORDER BY roll_no ASC"
                ).fetchall()

        return [Student(roll_no=int(r["roll_no"]), name=str(r["name"])) for r in rows]

    def add_student(self, roll_no: int, name: str) -> Student:
        cleaned = name.strip()
        if roll_no <= 0:
            raise ValueError("Roll number must be a positive integer.")
        if not cleaned:
            raise ValueError("Student name cannot be empty.")

        with self._connect() as conn:
            conn.execute(
                "INSERT INTO students (roll_no, name, created_at) VALUES (?, ?, ?)",
                (int(roll_no), cleaned, _utc_now_iso()),
            )
        return Student(roll_no=int(roll_no), name=cleaned)

    def update_student(self, roll_no: int, new_name: str) -> Student:
        cleaned = new_name.strip()
        if not cleaned:
            raise ValueError("Student name cannot be empty.")
        with self._connect() as conn:
            cur = conn.execute(
                "UPDATE students SET name = ? WHERE roll_no = ?",
                (cleaned, int(roll_no)),
            )
            if cur.rowcount == 0:
                raise LookupError(f"Student with roll_no={roll_no} not found.")
        return Student(roll_no=int(roll_no), name=cleaned)

    def delete_student(self, roll_no: int) -> bool:
        with self._connect() as conn:
            cur = conn.execute("DELETE FROM students WHERE roll_no = ?", (int(roll_no),))
            return cur.rowcount > 0

    def get_session_roster(
        self, date_str: str, subject: str, search: str = ""
    ) -> list[RosterEntry]:
        term = search.strip()
        params: list[object] = [date_str, subject]
        where_clause = ""
        if term:
            like = f"%{term}%"
            where_clause = "WHERE LOWER(s.name) LIKE LOWER(?) OR CAST(s.roll_no AS TEXT) LIKE ?"
            params.extend([like, like])

        with self._connect() as conn:
            rows = conn.execute(
                f"""
                SELECT s.roll_no, s.name, a.status, COALESCE(a.notes, '') AS notes
                FROM students s
                LEFT JOIN attendance a
                    ON a.roll_no = s.roll_no
                    AND a.date = ?
                    AND a.subject = ?
                {where_clause}
                ORDER BY s.roll_no ASC
                """,
                params,
            ).fetchall()

        return [
            RosterEntry(
                roll_no=int(r["roll_no"]),
                name=str(r["name"]),
                status=str(r["status"]) if r["status"] is not None else None,
                notes=str(r["notes"]),
            )
            for r in rows
        ]

    def save_attendance_batch(
        self,
        date_str: str,
        subject: str,
        records: Iterable[tuple[int, str] | tuple[int, str, str]],
    ) -> int:
        subject_clean = subject.strip()
        if not date_str or not subject_clean:
            raise ValueError("Date and subject are required.")

        now = _utc_now_iso()
        normalized: list[tuple[str, str, int, str, str, str]] = []
        for item in records:
            if len(item) == 3:
                roll_no, raw_status, raw_notes = item
            else:
                roll_no, raw_status = item
                raw_notes = ""
            status = str(raw_status).strip().upper()
            if status not in VALID_STATUSES:
                raise ValueError(f"Invalid attendance status: {raw_status!r}")
            notes = str(raw_notes or "").strip()
            normalized.append((date_str, subject_clean, int(roll_no), status, notes, now))

        if not normalized:
            return 0

        with self._connect() as conn:
            conn.executemany(
                """
                INSERT INTO attendance (date, subject, roll_no, status, notes, updated_at)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(date, subject, roll_no) DO UPDATE SET
                    status = excluded.status,
                    notes = excluded.notes,
                    updated_at = excluded.updated_at
                """,
                normalized,
            )
        return len(normalized)

    def query_records(
        self,
        *,
        from_date: str | None = None,
        to_date: str | None = None,
        roll_no: int | None = None,
        subject: str | None = None,
        status: str | None = None,
    ) -> list[AttendanceRecord]:
        clauses: list[str] = []
        params: list[object] = []

        if from_date:
            clauses.append("a.date >= ?")
            params.append(from_date)
        if to_date:
            clauses.append("a.date <= ?")
            params.append(to_date)
        if roll_no is not None:
            clauses.append("a.roll_no = ?")
            params.append(int(roll_no))
        if subject and subject != "All Subjects":
            clauses.append("a.subject = ?")
            params.append(subject)
        if status and status != "ALL":
            clauses.append("a.status = ?")
            params.append(status.upper())

        where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""

        with self._connect() as conn:
            rows = conn.execute(
                f"""
                SELECT a.date, a.subject, a.roll_no, s.name AS student_name, a.status, COALESCE(a.notes, '') AS notes
                FROM attendance a
                JOIN students s ON s.roll_no = a.roll_no
                {where_sql}
                ORDER BY a.date DESC, a.subject ASC, a.roll_no ASC
                """,
                params,
            ).fetchall()

        return [
            AttendanceRecord(
                date=str(r["date"]),
                subject=str(r["subject"]),
                roll_no=int(r["roll_no"]),
                student_name=str(r["student_name"]),
                status=str(r["status"]),
                notes=str(r["notes"]),
            )
            for r in rows
        ]

    def get_analytics(
        self,
        *,
        from_date: str | None = None,
        to_date: str | None = None,
        subject: str | None = None,
    ) -> AnalyticsSummary:
        clauses: list[str] = []
        params: list[object] = []

        if from_date:
            clauses.append("date >= ?")
            params.append(from_date)
        if to_date:
            clauses.append("date <= ?")
            params.append(to_date)
        if subject and subject != "All Subjects":
            clauses.append("subject = ?")
            params.append(subject)

        where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""

        with self._connect() as conn:
            total_students = int(
                conn.execute("SELECT COUNT(*) FROM students").fetchone()[0]
            )
            agg = conn.execute(
                f"""
                SELECT
                    COUNT(*) AS total_records,
                    COUNT(DISTINCT date || '|' || subject) AS session_count,
                    COALESCE(SUM(CASE WHEN status = 'PRESENT' THEN 1 ELSE 0 END), 0) AS present_count,
                    COALESCE(SUM(CASE WHEN status = 'ABSENT' THEN 1 ELSE 0 END), 0) AS absent_count,
                    COALESCE(SUM(CASE WHEN status = 'LATE' THEN 1 ELSE 0 END), 0) AS late_count
                FROM attendance
                {where_sql}
                """,
                params,
            ).fetchone()

            join_clauses = [f"a.{c}" for c in clauses]
            join_where = f"WHERE {' AND '.join(join_clauses)}" if join_clauses else ""
            per_student_rows = conn.execute(
                f"""
                SELECT
                    s.roll_no,
                    s.name,
                    COALESCE(SUM(CASE WHEN a.status = 'PRESENT' THEN 1 ELSE 0 END), 0) AS present_cnt,
                    COALESCE(SUM(CASE WHEN a.status = 'ABSENT' THEN 1 ELSE 0 END), 0) AS absent_cnt,
                    COALESCE(SUM(CASE WHEN a.status = 'LATE' THEN 1 ELSE 0 END), 0) AS late_cnt,
                    COUNT(a.id) AS total_cnt
                FROM students s
                LEFT JOIN attendance a ON a.roll_no = s.roll_no
                {join_where}
                GROUP BY s.roll_no, s.name
                ORDER BY s.roll_no ASC
                """,
                params,
            ).fetchall()

        total_records = int(agg["total_records"])
        session_count = int(agg["session_count"])
        present_count = int(agg["present_count"])
        absent_count = int(agg["absent_count"])
        late_count = int(agg["late_count"])

        denom = total_records or 1
        student_stats = tuple(
            StudentStat(
                roll_no=int(r["roll_no"]),
                name=str(r["name"]),
                present=int(r["present_cnt"]),
                absent=int(r["absent_cnt"]),
                late=int(r["late_cnt"]),
                total=int(r["total_cnt"]),
                attendance_rate=round(
                    ((int(r["present_cnt"]) + int(r["late_cnt"])) / int(r["total_cnt"])) * 100,
                    1,
                )
                if int(r["total_cnt"]) > 0
                else 0.0,
            )
            for r in per_student_rows
        )

        return AnalyticsSummary(
            total_students=total_students,
            total_records=total_records,
            session_count=session_count,
            present_count=present_count,
            absent_count=absent_count,
            late_count=late_count,
            present_pct=round((present_count / denom) * 100, 1) if total_records else 0.0,
            absent_pct=round((absent_count / denom) * 100, 1) if total_records else 0.0,
            late_pct=round((late_count / denom) * 100, 1) if total_records else 0.0,
            student_stats=student_stats,
        )

    def get_subject_breakdown(self) -> list[SubjectStat]:
        """Return aggregated attendance statistics grouped by subject."""
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT
                    subject,
                    COALESCE(SUM(CASE WHEN status = 'PRESENT' THEN 1 ELSE 0 END), 0) AS present_cnt,
                    COALESCE(SUM(CASE WHEN status = 'ABSENT' THEN 1 ELSE 0 END), 0) AS absent_cnt,
                    COALESCE(SUM(CASE WHEN status = 'LATE' THEN 1 ELSE 0 END), 0) AS late_cnt,
                    COUNT(*) AS total_cnt
                FROM attendance
                GROUP BY subject
                ORDER BY subject ASC
                """
            ).fetchall()

        result: list[SubjectStat] = []
        for r in rows:
            total = int(r["total_cnt"])
            present = int(r["present_cnt"])
            late = int(r["late_cnt"])
            rate = round(((present + late) / total) * 100, 1) if total > 0 else 0.0
            result.append(
                SubjectStat(
                    subject=str(r["subject"]),
                    present=present,
                    absent=int(r["absent_cnt"]),
                    late=late,
                    total=total,
                    attendance_rate=rate,
                )
            )
        return result

    def get_at_risk_students(self, threshold: float = 75.0) -> list[StudentStat]:
        """Return students whose attendance rate is strictly below threshold."""
        summary = self.get_analytics()
        return [
            stat
            for stat in summary.student_stats
            if stat.total > 0 and stat.attendance_rate < threshold
        ]
