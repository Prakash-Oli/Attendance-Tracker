"""CLI / desktop entrypoint for Attendance Tracker."""

from __future__ import annotations

import sys

from attendance_tracker.cli import main

if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
