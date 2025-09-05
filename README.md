# PyAttendanceLite

A simple and lightweight **attendance tracking system** built using Python.  
Uses plain text files (`student.txt` and `attendance.txt`) to manage attendance records without any database.

---

## Features

- Mark attendance easily with prompts (p = present, a = absent, l = late)  
- Stores student names in `student.txt` (one name per line)  
- Saves attendance logs in `attendance.txt` with date, student name, and status  
- Allows reviewing and editing attendance before saving  
- Displays a summary including attendance percentages per student  
- Minimal dependencies—built with standard Python libraries  

---

## Getting Started

### Prerequisites

- Python 3.x installed on your system  

### Setup

1. **Add students:**  
Create a file named `student.txt` in the project directory and add each student's name on a separate line.  
Example:
Suraj Bohara
Roshan Saud
Abhishek Dulal
Govind Chaudhary
Prakash Oli


2. **Run the script:**  
In the terminal or command prompt, navigate to the project folder and run:


3. **Follow prompts:**  
- Enter the attendance date (YYYY-MM-DD) or press Enter to use today’s date  
- Enter attendance status for each student (`p` for present, `a` for absent, `l` for late)  
- Review and edit the attendance entries if needed  
- Save attendance records to `attendance.txt`  

---

## File Format

- **student.txt**: Plain text file with student names, one per line  
- **attendance.txt**: Attendance log stored as CSV lines:  
  `date,student_name,status`  
Example entry:  
2025-09-04,Suraj Bohara,P
2025-09-04,Roshan Saud,P
2025-09-04,Abhishek Dulal,P
2025-09-04,Govind Chaudhary,P
2025-09-04,Prakash Oli,P


---

## Sample Output
Enter the date (YYYY-MM-DD) or leave blank for today:
Taking attendance for date: 2025-09-04
Suraj Bohara: P

Roshan Saud: P

Abhishek Dulal: P

Govind Chaudhary: P

Prakash Oli: P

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

## Customization

- Add or remove students by editing `student.txt`  
- Modify code in `attendance.py` to improve user prompts or add new features  
- Extend file handling to support other file formats like CSV or databases  

---

## License

This project is licensed under the MIT License. Feel free to use, modify, and share.

---

> Simple attendance, zero hassle.  
> — PyAttendanceLite




