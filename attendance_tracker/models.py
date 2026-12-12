"""Domain models and constants for Attendance Tracker."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class AttendanceStatus(str, Enum):
    PRESENT = "PRESENT"
    ABSENT = "ABSENT"
    LATE = "LATE"

    @property
    def badge(self) -> str:
        return {
            AttendanceStatus.PRESENT: "PRESENT",
            AttendanceStatus.ABSENT: "ABSENT",
            AttendanceStatus.LATE: "LATE",
        }[self]


DEFAULT_SUBJECTS: tuple[str, ...] = (
    "Mathematics",
    "Science",
    "English",
    "Physics",
    "Computer Science",
)


@dataclass(frozen=True, slots=True)
class Student:
    roll_no: int
    name: str


@dataclass(frozen=True, slots=True)
class RosterEntry:
    roll_no: int
    name: str
    status: str | None = None
    notes: str = ""


@dataclass(frozen=True, slots=True)
class AttendanceRecord:
    date: str
    subject: str
    roll_no: int
    student_name: str
    status: str
    notes: str = ""


@dataclass(frozen=True, slots=True)
class StudentStat:
    roll_no: int
    name: str
    present: int
    absent: int
    late: int
    total: int
    attendance_rate: float


@dataclass(frozen=True, slots=True)
class SubjectStat:
    subject: str
    present: int
    absent: int
    late: int
    total: int
    attendance_rate: float


@dataclass(frozen=True, slots=True)
class AnalyticsSummary:
    total_students: int
    total_records: int
    session_count: int
    present_count: int
    absent_count: int
    late_count: int
    present_pct: float
    absent_pct: float
    late_pct: float
    student_stats: tuple[StudentStat, ...]
