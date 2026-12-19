<div align="center">

# 🎓 Attendance Tracker

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Tkinter](https://img.shields.io/badge/Tkinter-Zero--Deps-4D4D4D?style=for-the-badge&logo=python&logoColor=white)](https://docs.python.org/3/library/tkinter.html)
[![SQLite](https://img.shields.io/badge/SQLite-07405E?style=for-the-badge&logo=sqlite&logoColor=white)](https://www.sqlite.org/)
[![License-MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

**A zero-dependency Python desktop & CLI application for student attendance tracking, live analytics, at-risk detection, and CSV/JSON/PDF reporting backed by SQLite.**

</div>

---

## 📸 Screenshots & Demo

![Attendance Tracker Dashboard](demo/attendance-dashboard.png)

- **Demo Video**: [Watch walkthrough (`demo/demo-video.mp4`)](demo/demo-video.mp4)
- **More Views**: [Students & At-Risk Analytics](demo/students-analytics.png) • [Reports & Exports](demo/reports-view.png) • [Light Mode](demo/light-mode.png)

---

## ✨ Key Features

- **Zero-Dependency Runtime**: Runs directly on Python's standard library (`tkinter`, `sqlite3`, `csv`, `json`, `calendar`) — no `pip install` required.
- **Duplicate-Safe SQLite Persistence**: Enforces `UNIQUE(date, subject, roll_no)` with `ON CONFLICT DO UPDATE` upserts, optional per-student notes, custom subject management, and SQLite `.backup()` snapshots.
- **Live Analytics & At-Risk Tracking**: Real-time Present/Absent/Late % KPI cards, per-student attendance rates, subject breakdowns, and `<75%` at-risk student filtering & highlighting.
- **Batch Marking, Notes & Shortcuts**: Filter rosters live (`Ctrl+F`), select all or individual students, attach attendance notes (double-click or **Add Note**), and save with `Ctrl+S`.
- **Light & Dark Theme Switcher**: Toggle cleanly between dark and light palettes from the header bar.
- **Built-In Calendar Date Picker**: Custom calendar popup alongside `YYYY-MM-DD` inputs.
- **CSV, JSON & Native PDF 1.4 Exports**: Export filtered reports to UTF-8 CSV (with notes), structured JSON with analytics metadata, or paginated multi-page PDF reports.
- **Headless CLI Mode**: Query stats, create SQLite backups, and export CSV/JSON/PDF reports directly from the terminal.

---

## 🚀 Quick Start

Ensure **Python 3.10+** is installed.

```bash
git clone https://github.com/Prakash-Oli/Attendance-Tracker.git
cd Attendance-Tracker
python main.py
```

On first launch, `attendance_system.db` initializes automatically and imports the sample roster from `student.txt` (116 students).

### Headless CLI Options

```bash
# Print live analytics summary
python main.py --stats

# Filter and export reports without opening the GUI
python main.py --subject Mathematics --from-date 2026-12-01 --to-date 2026-12-31 --export-csv report.csv --export-pdf report.pdf --export-json report.json

# Create a SQLite snapshot backup
python main.py --backup ./backups/attendance_backup.db
```

---

## 🧪 Running Tests

```bash
python -m pytest -v
```

---

## 📁 Project Structure

```text
Attendance-Tracker/
├── .github/workflows/ci.yml                   # GitHub Actions pytest matrix
├── demo/                                      # App screenshots & walkthrough video
│   ├── attendance-dashboard.png
│   ├── students-analytics.png
│   ├── reports-view.png
│   ├── light-mode.png
│   └── demo-video.mp4
├── main.py                                    # CLI / GUI entrypoint
├── pyproject.toml                             # Project metadata & pytest configuration
├── student.txt                                # Sample 116-student roster
├── attendance_tracker/
│   ├── __init__.py
│   ├── cli.py                                 # Headless CLI runner & argument parser
│   ├── models.py                              # Dataclasses & status definitions
│   ├── database.py                            # SQLite schema, CRUD, notes, subjects, backups & analytics
│   ├── exporter.py                            # CSV, JSON & zero-dependency PDF 1.4 exporters
│   └── ui.py                                  # Dark/Light Tkinter desktop interface
├── tests/
│   ├── test_cli.py                            # Headless CLI tests
│   ├── test_database.py                       # Database, upsert, notes & analytics tests
│   ├── test_exporter.py                       # CSV, JSON & multipage PDF export tests
│   └── test_ui_smoke.py                       # Tkinter UI integration smoke tests
├── Automated Attendance Management System.ipynb
└── LICENSE
```

---

## 📄 License

Licensed under the [MIT License](LICENSE). Built by [Prakash Oli](https://github.com/Prakash-Oli).
