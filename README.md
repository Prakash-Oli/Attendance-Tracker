# PyAttendanceLite

A simple and lightweight **attendance tracking system** built using Python.  
Uses plain text files (`student.txt` and `attendance.txt`) to manage attendance records without any database.

---

## ✨ Features

- Mark attendance quickly with easy prompts (`p` = present, `a` = absent, `l` = late)  
- Store student names in `student.txt` (one name per line)  
- Save attendance logs in `attendance.txt` with date, student name, and status  
- Review and edit attendance entries interactively before saving  
- Get a summary including attendance percentages per student  
- Minimal dependencies—uses only standard Python libraries

---

## 🚀 Getting Started

### Prerequisites

- Python 3.x installed on your system  

### Setup

1. **Add students**  
Create a file named `student.txt` in the project directory and add each student's name on a separate line.  
Example:

- Suraj Bohara  
- Roshan Saud  
- Abhishek Dulal  
- Govind Chaudhary  
- Prakash Oli  

2. **Run the script**  
Open terminal or command prompt, navigate to the project folder, and run:


3. **Follow the prompts**  
- Enter the attendance date in YYYY-MM-DD format or press Enter to use today’s date  
- Enter attendance status for each student (`p` for present, `a` for absent, `l` for late)  
- Review and edit the attendance entries if needed  
- Attendance records get saved to `attendance.txt`

---

## 📂 File Format

- **student.txt**:  
  - Plain text file  
  - Each student’s name on its own line  
Example:  
  - Suraj Bohara  
  - Roshan Saud  
  - Abhishek Dulal  
  - Govind Chaudhary  
  - Prakash Oli  

- **attendance.txt**:  
  - CSV-style lines, each line contains:  
    ```
    date,student_name,status
    ```  
Example entries:  
2025-09-04,Suraj Bohara,P</br>
2025-09-04,Roshan Saud,P</br>
2025-09-04,Abhishek Dulal,P</br>
2025-09-04,Govind Chaudhary,P</br>
2025-09-04,Prakash Oli,P


---

## 📊 Sample Output

Enter the date (YYYY-MM-DD) or leave blank for today:
Taking attendance for date: 2025-09-04

Suraj Bohara: p</br>
Roshan Saud: p</br>
Abhishek Dulal: p</br>
Govind Chaudhary: p</br>
Prakash Oli: p</br></br>

Attendance Summary:

Total Students: 5

Present: 5

Absent: 0

Late: 0

Overall Attendance Percentage:

Suraj Bohara: 100.0%

Roshan Saud: 100.0%

Abhishek Dulal: 100.0%

Govind Chaudhary: 100.0%

Prakash Oli: 100.0%


---

## ⚙️ Customization

- Add or remove students by editing the `student.txt` file  
- Modify `attendance.py` to improve prompts or add new features  
- Extend file handling to support CSV, Excel, or databases as needed

---

## 📄 License

This project is licensed under the **MIT License** — feel free to use, modify, and share it freely.

---

> Simple attendance, zero hassle.  
> — PyAttendanceLite

