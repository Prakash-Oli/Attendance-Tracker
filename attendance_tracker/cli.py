"""Headless CLI runner for Attendance Tracker automation and reporting."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Sequence

from .database import AttendanceDatabase
from .exporter import export_attendance_csv, export_attendance_json, export_attendance_pdf


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Attendance Tracker — Launch desktop UI or run headless reports."
    )
    parser.add_argument(
        "--db",
        default="attendance_system.db",
        help="Path to SQLite database file (default: ./attendance_system.db)",
    )
    parser.add_argument(
        "--students",
        default="student.txt",
        help="Path to initial student list file (default: ./student.txt)",
    )
    parser.add_argument(
        "--stats",
        action="store_true",
        help="Print attendance analytics summary to stdout without launching UI",
    )
    parser.add_argument("--subject", default=None, help="Filter reports/stats by subject")
    parser.add_argument("--from-date", default=None, help="Start date filter (YYYY-MM-DD)")
    parser.add_argument("--to-date", default=None, help="End date filter (YYYY-MM-DD)")
    parser.add_argument("--export-csv", default=None, help="Export matching records to CSV")
    parser.add_argument("--export-pdf", default=None, help="Export matching records to PDF")
    parser.add_argument("--export-json", default=None, help="Export matching records to JSON")
    parser.add_argument("--backup", default=None, help="Write SQLite backup snapshot to path")
    return parser


def run_headless(args: argparse.Namespace) -> int:
    """Execute non-GUI CLI actions and return exit code."""
    db = AttendanceDatabase(args.db)
    student_path = Path(args.students)
    if db.count_students() == 0 and student_path.exists():
        db.import_students_from_file(student_path)

    records = db.query_records(
        from_date=args.from_date,
        to_date=args.to_date,
        subject=args.subject,
    )
    analytics = db.get_analytics(
        from_date=args.from_date,
        to_date=args.to_date,
        subject=args.subject,
    )

    if args.export_csv:
        count = export_attendance_csv(args.export_csv, records)
        print(f"Exported {count} record(s) to CSV: {args.export_csv}")

    if args.export_pdf:
        breakdown = db.get_subject_breakdown()
        count = export_attendance_pdf(
            args.export_pdf,
            records,
            analytics=analytics,
            subject_breakdown=breakdown,
        )
        print(f"Exported {count} record(s) to PDF: {args.export_pdf}")

    if args.export_json:
        count = export_attendance_json(args.export_json, records, analytics=analytics)
        print(f"Exported {count} record(s) to JSON: {args.export_json}")

    if args.backup:
        dest = db.backup_to(args.backup)
        print(f"Database backed up to: {dest}")

    if args.stats:
        print(
            f"Students: {analytics.total_students} | "
            f"Sessions: {analytics.session_count} | "
            f"Records: {analytics.total_records} | "
            f"Present: {analytics.present_pct:.1f}% | "
            f"Absent: {analytics.absent_pct:.1f}% | "
            f"Late: {analytics.late_pct:.1f}%"
        )

    return 0


def has_headless_flags(args: argparse.Namespace) -> bool:
    return any(
        [
            args.stats,
            args.export_csv,
            args.export_pdf,
            args.export_json,
            args.backup,
        ]
    )


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if has_headless_flags(args):
        return run_headless(args)

    from .ui import launch_app

    launch_app(db_path=args.db, student_file=args.students)
    return 0
