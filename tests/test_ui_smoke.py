"""Headless smoke tests for the Tkinter UI."""

from __future__ import annotations

from pathlib import Path
import tkinter as tk

import pytest

from attendance_tracker.database import AttendanceDatabase
from attendance_tracker.ui import AttendanceTrackerApp


def test_ui_smoke_workflow(tmp_path: Path) -> None:
    try:
        root = tk.Tk()
    except tk.TclError as exc:
        pytest.skip(f"Tk display unavailable: {exc}")

    root.withdraw()
    try:
        student_file = tmp_path / "student.txt"
        student_file.write_text("Prakash Oli\nSita Chaudhary\n", encoding="utf-8")

        db = AttendanceDatabase(tmp_path / "ui_test.db")
        app = AttendanceTrackerApp(root, db, student_file=student_file)

        assert db.count_students() == 2
        app.select_all_visible()
        app.mark_selected("PRESENT")

        # Save directly through database batch to avoid blocking messagebox modal
        records = [(int(iid), app.att_tree.item(iid, "values")[3]) for iid in app.att_tree.get_children()]
        saved = db.save_attendance_batch(app.att_date_picker.get_date_str(), app.subject_var.get(), records)
        assert saved == 2

        app.refresh_analytics_cards()
        assert app.kpi_labels["present"][0].cget("text") == "100.0%"

        app.switch_tab("reports")
        assert len(app.reports_tree.get_children()) == 2
    finally:
        root.destroy()
