"""Attendance Tracker package."""

__version__ = "2.1.0"

from .database import AttendanceDatabase
from .models import (
    AnalyticsSummary,
    AttendanceRecord,
    AttendanceStatus,
    RosterEntry,
    Student,
    StudentStat,
    SubjectStat,
)

__all__ = [
    "__version__",
    "AnalyticsSummary",
    "AttendanceDatabase",
    "AttendanceRecord",
    "AttendanceStatus",
    "RosterEntry",
    "Student",
    "StudentStat",
    "SubjectStat",
]
