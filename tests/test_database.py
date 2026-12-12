"""Unit tests for SQLite database layer and analytics."""

from __future__ import annotations

from pathlib import Path
import sqlite3

import pytest

from attendance_tracker.database import AttendanceDatabase


def test_import_students_is_idempotent(tmp_path: Path) -> None:
    sample = tmp_path / "students.txt"
    sample.write_text("Alice\nBob\n\nAlice\nCharlie\n", encoding="utf-8")

    db = AttendanceDatabase(tmp_path / "test.db")
    first = db.import_students_from_file(sample)
    second = db.import_students_from_file(sample)

    assert first["imported"] == 3
    assert first["total"] == 3
    assert second["imported"] == 0
    assert second["total"] == 3


def test_student_crud_and_search(tmp_path: Path) -> None:
    db = AttendanceDatabase(tmp_path / "test.db")
    db.add_student(101, "Prakash Oli")
    db.add_student(102, "Anita Gurung")

    assert [s.name for s in db.list_students("anita")] == ["Anita Gurung"]
    assert [s.roll_no for s in db.list_students("101")] == [101]

    updated = db.update_student(101, "Prakash Oli Jr.")
    assert updated.name == "Prakash Oli Jr."

    with pytest.raises(sqlite3.IntegrityError):
        db.add_student(101, "Duplicate Roll")

    assert db.delete_student(102) is True
    assert db.count_students() == 1


def test_save_attendance_upserts_without_duplicates_and_loads_roster(tmp_path: Path) -> None:
    db = AttendanceDatabase(tmp_path / "test.db")
    db.add_student(1, "Student One")
    db.add_student(2, "Student Two")

    db.save_attendance_batch("2026-12-11", "Mathematics", [(1, "PRESENT"), (2, "ABSENT")])
    # Re-saving same session updates status in place instead of inserting duplicate rows
    db.save_attendance_batch("2026-12-11", "Mathematics", [(1, "LATE"), (2, "PRESENT")])

    records = db.query_records(from_date="2026-12-11", to_date="2026-12-11", subject="Mathematics")
    assert len(records) == 2
    status_by_roll = {r.roll_no: r.status for r in records}
    assert status_by_roll == {1: "LATE", 2: "PRESENT"}

    roster = db.get_session_roster("2026-12-11", "Mathematics")
    assert [(r.roll_no, r.status) for r in roster] == [(1, "LATE"), (2, "PRESENT")]


def test_analytics_calculates_rates_and_per_student_breakdown(tmp_path: Path) -> None:
    db = AttendanceDatabase(tmp_path / "test.db")
    db.add_student(1, "Alice")
    db.add_student(2, "Bob")

    db.save_attendance_batch("2026-12-10", "Physics", [(1, "PRESENT"), (2, "ABSENT")])
    db.save_attendance_batch("2026-12-11", "Physics", [(1, "LATE"), (2, "PRESENT")])

    summary = db.get_analytics(subject="Physics")
    assert summary.total_students == 2
    assert summary.total_records == 4
    assert summary.session_count == 2
    assert summary.present_count == 2
    assert summary.absent_count == 1
    assert summary.late_count == 1
    assert summary.present_pct == 50.0
    assert summary.absent_pct == 25.0
    assert summary.late_pct == 25.0

    alice_stat = next(s for s in summary.student_stats if s.roll_no == 1)
    bob_stat = next(s for s in summary.student_stats if s.roll_no == 2)
    assert alice_stat.attendance_rate == 100.0
    assert bob_stat.attendance_rate == 50.0


def test_subjects_management_and_notes_persistence(tmp_path: Path) -> None:
    db = AttendanceDatabase(tmp_path / "test.db")
    subjects = db.list_subjects()
    assert "Mathematics" in subjects

    db.add_subject("Data Structures")
    assert "Data Structures" in db.list_subjects()
    assert db.delete_subject("Data Structures") is True

    db.add_student(1, "Rita Lama")
    db.save_attendance_batch(
        "2026-12-11",
        "Mathematics",
        [(1, "LATE", "School bus delayed")],
    )

    roster = db.get_session_roster("2026-12-11", "Mathematics")
    assert roster[0].notes == "School bus delayed"

    records = db.query_records(roll_no=1)
    assert records[0].notes == "School bus delayed"


def test_backup_integrity_subject_breakdown_and_at_risk(tmp_path: Path) -> None:
    db = AttendanceDatabase(tmp_path / "source.db")
    db.add_student(1, "High Attendance")
    db.add_student(2, "Low Attendance")

    db.save_attendance_batch("2026-12-10", "Physics", [(1, "PRESENT"), (2, "ABSENT")])
    db.save_attendance_batch("2026-12-11", "Physics", [(1, "PRESENT"), (2, "ABSENT")])

    assert db.check_integrity() is True
    backup_file = db.backup_to(tmp_path / "backups" / "snapshot.db")
    assert backup_file.exists()

    restored = AttendanceDatabase(backup_file)
    assert restored.count_students() == 2

    breakdown = db.get_subject_breakdown()
    assert len(breakdown) == 1
    assert breakdown[0].subject == "Physics"
    assert breakdown[0].attendance_rate == 50.0

    at_risk = db.get_at_risk_students(threshold=75.0)
    assert [s.roll_no for s in at_risk] == [2]
