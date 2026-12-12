<div align="center">

# 🎓 Attendance Tracker

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Tkinter](https://img.shields.io/badge/Tkinter-Zero--Deps-4D4D4D?style=for-the-badge&logo=python&logoColor=white)](https://docs.python.org/3/library/tkinter.html)
[![SQLite](https://img.shields.io/badge/SQLite-07405E?style=for-the-badge&logo=sqlite&logoColor=white)](https://www.sqlite.org/)
[![License-MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

**A zero-dependency Python desktop application for student attendance tracking, live analytics, and CSV/PDF reporting backed by SQLite.**

</div>

---

## ✨ Key Features

- **Zero-Dependency Runtime**: Runs directly on Python's standard library (`tkinter`, `sqlite3`, `csv`, `calendar`) — no `pip install` required.
- **Duplicate-Safe SQLite Persistence**: Enforces `UNIQUE(date, subject, roll_no)` with `ON CONFLICT DO UPDATE` upserts and foreign-key cascades, pre-loading saved statuses when switching dates or subjects.
- **Live Analytics KPI Cards**: Real-time Present %, Absent %, Late %, session count, and per-student attendance percentage breakdown.
- **Batch Marking & Live Search**: Filter rosters in real time, select all or individual students, and batch-mark `PRESENT`, `ABSENT`, or `LATE`.
- **Built-In Calendar Date Picker**: Dark-themed calendar popup alongside `YYYY-MM-DD` date inputs.
- **CSV & Native PDF 1.4 Exports**: Export filtered reports to UTF-8 CSV or formatted, paginated multi-page PDF reports.
- **Automated Test Suite**: Verified with `pytest` across database operations, analytics, CSV/PDF exports, and Tkinter UI smoke workflows.

---

## 🚀 Quick Start

Ensure **Python 3.10+** is installed.

```bash
git clone https://github.com/Prakash-Oli/Attendance-Tracker.git
cd Attendance-Tracker
python main.py
```

On first launch, `attendance_system.db` initializes automatically and imports the sample roster from `student.txt` (116 students).

Optional CLI flags:

```bash
python main.py --db ./custom.db --students ./student.txt
```

---

## 🧪 Running Tests

```bash
python -m pytest
```

---

## 📁 Project Structure

```text
Attendance-Tracker/
├── main.py                                    # CLI / GUI entrypoint
├── pyproject.toml                             # Project metadata & pytest configuration
├── student.txt                                # Sample 116-student roster
├── attendance_tracker/
│   ├── __init__.py
│   ├── models.py                              # Dataclasses & status definitions
│   ├── database.py                            # SQLite schema, CRUD, upsert & analytics
│   ├── exporter.py                            # CSV & zero-dependency PDF 1.4 exporters
│   └── ui.py                                  # Dark-themed Tkinter desktop interface
├── tests/
│   ├── test_database.py                       # Database, upsert & analytics tests
│   ├── test_exporter.py                       # CSV & multipage PDF export tests
│   └── test_ui_smoke.py                       # Tkinter UI integration smoke test
├── Automated Attendance Management System.ipynb
└── LICENSE
```

---

## 📄 License

Licensed under the [MIT License](LICENSE). Built by [Prakash Oli](https://github.com/Prakash-Oli).
