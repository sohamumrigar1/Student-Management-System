
import sqlite3
import os

# Create database folder
os.makedirs("database", exist_ok=True)

# Connect to SQLite database
conn = sqlite3.connect("database/students.db")

# Create cursor
cursor = conn.cursor()

# Create students table
cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    roll_no TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL,
    email TEXT,
    branch TEXT,
    semester INTEGER,
    phone TEXT
)
""")


# Create attendance table
cursor.execute("""
CREATE TABLE IF NOT EXISTS attendance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL,
    attendance_date TEXT NOT NULL,
    status TEXT NOT NULL CHECK(status IN ('Present', 'Absent')),
    FOREIGN KEY (student_id) REFERENCES students(id),
    UNIQUE(student_id, attendance_date)
)
""")


# Create marks table
cursor.execute("""
CREATE TABLE IF NOT EXISTS marks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL,
    exam_name TEXT NOT NULL,
    subject TEXT NOT NULL,
    marks_obtained REAL NOT NULL,
    max_marks REAL NOT NULL,
    FOREIGN KEY (student_id) REFERENCES students(id),
    UNIQUE(student_id, exam_name, subject),
    CHECK(marks_obtained >= 0),
    CHECK(max_marks > 0),
    CHECK(marks_obtained <= max_marks)
)
""")


# Save changes
conn.commit()

# Close connection
conn.close()

print("Database created successfully!")
print("Students table created successfully!")
