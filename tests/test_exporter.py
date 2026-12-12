"""Unit tests for CSV and PDF 1.4 exporters."""

from __future__ import annotations

import csv
from pathlib import Path

from attendance_tracker.database import AttendanceDatabase
from attendance_tracker.exporter import export_attendance_csv, export_attendance_pdf


def test_export_attendance_csv(tmp_path: Path) -> None:
    db = AttendanceDatabase(tmp_path / "test.db")
    db.add_student(1, "Suraj Bohara")
    db.add_student(2, "Roshan Saud")
    db.save_attendance_batch("2026-12-11", "Science", [(1, "PRESENT"), (2, "LATE")])

    records = db.query_records()
    out_csv = tmp_path / "report.csv"
    count = export_attendance_csv(out_csv, records)

    assert count == 2
    with out_csv.open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.reader(handle))

    assert rows[0] == ["Date", "Subject", "Roll No", "Student Name", "Status"]
    assert rows[1] == ["2026-12-11", "Science", "1", "Suraj Bohara", "PRESENT"]
    assert rows[2] == ["2026-12-11", "Science", "2", "Roshan Saud", "LATE"]


def test_export_attendance_pdf_generates_valid_multipage_pdf(tmp_path: Path) -> None:
    db = AttendanceDatabase(tmp_path / "test.db")
    for idx in range(1, 86):
        db.add_student(idx, f"Student {idx:03d}")
    db.save_attendance_batch(
        "2026-12-11",
        "Computer Science",
        [(idx, "PRESENT" if idx % 3 else "ABSENT") for idx in range(1, 86)],
    )

    records = db.query_records()
    analytics = db.get_analytics()
    out_pdf = tmp_path / "report.pdf"
    count = export_attendance_pdf(out_pdf, records, analytics=analytics)

    raw = out_pdf.read_bytes()
    assert count == 85
    assert raw.startswith(b"%PDF-1.4\n")
    assert raw.rstrip().endswith(b"%%EOF")
    assert b"Page 1 of 3" in raw
    assert b"Page 3 of 3" in raw
    assert b"Student 001" in raw
