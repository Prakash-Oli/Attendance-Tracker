"""Tests for headless CLI mode in attendance_tracker.cli."""

from __future__ import annotations

import json
from pathlib import Path

from attendance_tracker.cli import main
from attendance_tracker.database import AttendanceDatabase


def test_cli_stats_and_exports(tmp_path: Path, capsys) -> None:
    db_path = tmp_path / "cli.db"
    students_path = tmp_path / "students.txt"
    students_path.write_text("Prakash Oli\nAnita Gurung\n", encoding="utf-8")

    db = AttendanceDatabase(db_path)
    db.import_students_from_file(students_path)
    db.save_attendance_batch(
        "2026-12-11",
        "Mathematics",
        [(1, "PRESENT", "On time"), (2, "ABSENT", "Sick leave")],
    )

    csv_out = tmp_path / "out.csv"
    json_out = tmp_path / "out.json"
    pdf_out = tmp_path / "out.pdf"
    backup_out = tmp_path / "backup.db"

    rc = main(
        [
            "--db",
            str(db_path),
            "--students",
            str(students_path),
            "--stats",
            "--export-csv",
            str(csv_out),
            "--export-json",
            str(json_out),
            "--export-pdf",
            str(pdf_out),
            "--backup",
            str(backup_out),
        ]
    )

    assert rc == 0
    stdout = capsys.readouterr().out
    assert "Students: 2" in stdout
    assert "Present: 50.0%" in stdout
    assert csv_out.exists()
    assert pdf_out.read_bytes().startswith(b"%PDF-1.4\n")
    assert backup_out.exists()

    payload = json.loads(json_out.read_text(encoding="utf-8"))
    assert payload["count"] == 2
    assert payload["analytics"]["absent_pct"] == 50.0
