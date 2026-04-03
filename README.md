<div align="center">

# 🎓 Automated Attendance Management System

[![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Tkinter](https://img.shields.io/badge/Tkinter-4D4D4D?style=for-the-badge&logo=python&logoColor=white)](https://docs.python.org/3/library/tkinter.html)
[![SQLite](https://img.shields.io/badge/SQLite-07405E?style=for-the-badge&logo=sqlite&logoColor=white)](https://www.sqlite.org/)
[![License-MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Made with Love](https://img.shields.io/badge/Made%20with-Python-red.svg)](https://www.python.org/)

**A production-ready desktop application that streamlines student attendance tracking with a modern dark-themed UI.**

</div>

---

## 📌 Overview

**Automated Attendance Management System** is a robust Python/Tkinter application built for instant deployment. It eliminates manual record-keeping by providing a smart, error-proof interface with real-time database management. Perfect for educators and administrators, it features live analytics, smart duplicate prevention, and professional report exports. 🚀

## 📊 Live Demo

<div align="center">

**📹 [CLICK HERE FOR DEMO VIDEOS (25MB ZIP)](./demo-videos.zip)**  
*304MB HD → 22MB compressed • Full CRUD + Search demos*
</div>

## ✨ Key Features

- **✅ Efficient Attendance Tracking**: `PRESENT`, `ABSENT`, and `LATE` buttons with multi-select checkboxes for batch operations.
- **✅ Zero-Setup Database**: Built-in SQLite database that auto-creates tables and handles records locally with zero configuration required.
- **✅ Live Analytics Dashboard**: Real-time visual metrics showing Present/Absent/Late (P%/A%/L%) percentages and statistics.
- **✅ Professional Exports**: Instant generation of CSV and PDF reports for professional-grade record keeping.
- **✅ Seamless Data Import**: Pre-loaded student sample data with a flexible text file (`student.txt`) import mechanism.
- **✅ Modern Aesthetics**: Fully responsive dark-themed UI designed for clarity and reduced eye strain.

## 🛠️ Tech Stack

- **Frontend**: Python `Tkinter`, `tkcalendar`
- **Database**: SQLite3 (Local, Serverless)
- **Data Export**: Built-in CSV & PDF libraries

## 🚀 Quick Start

Ensure you have **Python 3.8+** installed on your system.

### Option 1: Running the Application directly (If exported to `main.py`)
1. **Clone the repository:**
   ```bash
   git clone https://github.com/Prakash-Oli/Automated-Attendance-Management-System.git
   cd Automated-Attendance-Management-System
   ```
2. **Install dependencies:**
   This project relies on `tkcalendar` for UI calendar widgets.
   ```bash
   pip install tkcalendar
   ```
3. **Run the script:**
   The database will auto-initialize on the first run.
   ```bash
   python main.py
   ```

### Option 2: Running via Jupyter Notebook
You can also run the application interactively:
1. Open the `.ipynb` file in your editor or start Jupyter:
   ```bash
   jupyter notebook "Automated Attendance Management System.ipynb"
   ```
2. Execute all the cells inside the notebook to launch the UI.

## 💡 Why This Project?

- **Production Features**: Focuses on stability, featuring CSV exports, live filtering, and an error-proof UI.
- **Zero-Dependency Deployment Philosophy**: No complex setup network configuration—it "just works" right out of the box locally.
- **Full-Stack Desktop Competency**: Demonstrates proficiency in weaving together UI components, state management, and relational database logic (SQLite) within a single robust application loop.

---
## 📄 License

This project is licensed under the [MIT License](LICENSE).

<div align="center">
Built with ❤️ by Prakash Oli
</div>
