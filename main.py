"""CLI / desktop entrypoint for Attendance Tracker."""

from __future__ import annotations

import argparse
from pathlib import Path

from attendance_tracker.ui import launch_app


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Launch the Attendance Tracker desktop app.")
    parser.add_argument(
        "--db",
        default=str(Path(__file__).resolve().parent / "attendance_system.db"),
        help="Path to SQLite database file (default: ./attendance_system.db)",
    )
    parser.add_argument(
        "--students",
        default=str(Path(__file__).resolve().parent / "student.txt"),
        help="Path to initial student list file (default: ./student.txt)",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    launch_app(db_path=args.db, student_file=args.students)


if __name__ == "__main__":
    main()
