
# Student Management System

A web-based Student Management System developed using Python Flask and SQLite. This application helps administrators manage student information, attendance, marks and academic results through a simple web interface.

## Project Overview

The Student Management System provides a centralized platform for managing student academic records.

Administrators can add, view, update and delete student details, record attendance, manage examination marks and view student results.

## Features

- Admin Login and Logout
- Student Registration
- View Student Records
- Edit Student Details
- Delete Student Records
- Attendance Management
- Marks Management
- Student Result Calculation
- Percentage and Grade Calculation
- Excel Export
- PDF Report Export
- CSV Student Import
- Input Validation
- Session Security

## Technologies Used

- Python
- Flask
- SQLite
- HTML
- CSS
- Bootstrap (only if used in the project)
- JavaScript (only if used in the project)
- VS Code

## Project Structure

Student-Management-System/
│
├── app.py
├── database.py
├── database/
│   └── students.db
│
├── templates/
│   ├── home.html
│   ├── login.html
│   ├── dashboard.html
│   ├── students.html
│   ├── edit_student.html
│   ├── attendance.html
│   ├── marks.html
│   ├── results.html
│   └── import_students.html
│
├── static/
│   └── style.css
│
├── README.md
└── requirements.txt

## Installation and Setup

### 1. Clone the Repository

git clone https://github.com/sohamumrigar1/Student-Management-System.git

### 2. Open the Project Folder

cd Student-Management-System

### 3. Install Required Libraries

pip install -r requirements.txt

### 4. Run the Application

python app.py

### 5. Open in Browser

http://127.0.0.1:5000/

## Database

SQLite is used to store student information, attendance records and examination marks.

## Application Modules

1. Student Management
2. Attendance Management
3. Marks Management
4. Result Management
5. Admin Dashboard
6. Data Import and Export

## Future Improvements

- Student Login Portal
- Email Notifications
- Advanced Performance Analytics
- Student Profile Photos
- Cloud Database Integration

## Developer

Computer Engineering Student

## License

This project is developed for educational and learning purposes.

## Application Screenshots

### Home Page
![Home Page](screenshots/Home.png)

### Admin Dashboard
![Admin Dashboard](screenshots/dashboard.png)

### Student Management
![Student Management](screenshots/students.png)

### Attendance Management
![Attendance Management](screenshots/Attendance.png)

### Marks Management
![Marks Management](screenshots/Marks.png)
