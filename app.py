import csv
import io
import re
import os 
from datetime import datetime,timedelta
from flask import request, render_template
from openpyxl import Workbook
from flask import send_file
from io import BytesIO
from io import BytesIO
from flask import send_file
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from flask import (
    Flask, render_template, request,
    redirect, url_for, session
)
import sqlite3
from functools import wraps
from werkzeug.security import check_password_hash

app = Flask(__name__)
# Maximum CSV upload size: 2 MB
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024
# Development secret key. Replace before deployment.
# Secret key configuration
app.secret_key = os.environ.get(
    "SECRET_KEY",
    "local-development-key-change-before-deployment"
)

# Session security settings
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

# Local development uses HTTP, so Secure must be False.
app.config["SESSION_COOKIE_SECURE"] = False

# Session expires after 30 minutes
app.permanent_session_lifetime = timedelta(minutes=30)

# =====================================
# STUDENT FORM VALIDATION
# =====================================
def validate_student(roll_no, name, email, semester, phone):

    if not roll_no or not name:
        return "Roll number and name are required!"

    if email and not re.fullmatch(
        r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
        email
    ):
        return "Please enter a valid email address!"

    if semester:
        if not semester.isdigit() or not 1 <= int(semester) <= 8:
            return "Semester must be between 1 and 8!"

    if phone and not re.fullmatch(r"[0-9]{10}", phone):
        return "Phone number must contain exactly 10 digits!"

    return None

# Database connection
def get_db_connection():
    conn = sqlite3.connect("database/students.db")
    conn.row_factory = sqlite3.Row
    return conn


# Login protection
def login_required(function):

    @wraps(function)
    def wrapper(*args, **kwargs):

        if "admin" not in session:
            return redirect(url_for("login"))

        return function(*args, **kwargs)

    return wrapper
# =====================================
# ATTENDANCE MANAGEMENT WITH VALIDATION
# =====================================
@app.route("/attendance", methods=["GET", "POST"])
@login_required
def attendance():

    message = ""

    if request.method == "POST":

        student_id = request.form.get("student_id", "").strip()
        attendance_date = request.form.get("attendance_date", "").strip()
        status = request.form.get("status", "").strip()

        if not student_id:
            message = "Please select a student!"

        elif not attendance_date:
            message = "Please select an attendance date!"

        elif status not in ["Present", "Absent"]:
            message = "Invalid attendance status!"

        else:
            try:
                datetime.strptime(attendance_date, "%Y-%m-%d")

                conn = get_db_connection()

                student = conn.execute(
                    "SELECT id FROM students WHERE id = ?",
                    (student_id,)
                ).fetchone()

                if student is None:
                    message = "Selected student does not exist!"

                else:
                    try:
                        conn.execute("""
                            INSERT INTO attendance
                            (student_id, attendance_date, status)
                            VALUES (?, ?, ?)
                        """, (student_id, attendance_date, status))

                        conn.commit()
                        message = "Attendance marked successfully!"

                    except sqlite3.IntegrityError:
                        message = "Attendance already marked for this student on this date!"

                conn.close()

            except ValueError:
                message = "Please enter a valid date!"

    conn = get_db_connection()

    student_list = conn.execute(
        "SELECT * FROM students ORDER BY name"
    ).fetchall()

    attendance_list = conn.execute("""
        SELECT
            attendance.id,
            students.roll_no,
            students.name,
            attendance.attendance_date,
            attendance.status
        FROM attendance
        JOIN students
        ON attendance.student_id = students.id
        ORDER BY attendance.attendance_date DESC
    """).fetchall()

    conn.close()

    return render_template(
        "attendance.html",
        students=student_list,
        records=attendance_list,
        message=message
    )

# =====================================
# MARKS MANAGEMENT WITH VALIDATION
# =====================================
@app.route("/marks", methods=["GET", "POST"])
@login_required
def marks():

    message = ""

    if request.method == "POST":

        student_id = request.form.get("student_id", "").strip()
        exam_name = request.form.get("exam_name", "").strip()
        subject = request.form.get("subject", "").strip()

        obtained_text = request.form.get("marks_obtained", "").strip()
        maximum_text = request.form.get("max_marks", "").strip()

        if not student_id:
            message = "Please select a student!"

        elif not exam_name:
            message = "Exam name is required!"

        elif not subject:
            message = "Subject name is required!"

        elif not obtained_text or not maximum_text:
            message = "Please enter both marks!"

        else:
            try:
                obtained = float(obtained_text)
                maximum = float(maximum_text)

                if maximum <= 0:
                    message = "Maximum marks must be greater than zero!"

                elif obtained < 0:
                    message = "Obtained marks cannot be negative!"

                elif obtained > maximum:
                    message = "Obtained marks cannot exceed maximum marks!"

                else:
                    conn = get_db_connection()

                    student = conn.execute(
                        "SELECT id FROM students WHERE id = ?",
                        (student_id,)
                    ).fetchone()

                    if student is None:
                        message = "Selected student does not exist!"

                    else:
                        try:
                            conn.execute("""
                                INSERT INTO marks
                                (student_id, exam_name, subject,
                                 marks_obtained, max_marks)
                                VALUES (?, ?, ?, ?, ?)
                            """, (
                                student_id, exam_name, subject,
                                obtained, maximum
                            ))

                            conn.commit()
                            message = "Marks added successfully!"

                        except sqlite3.IntegrityError:
                            message = "Marks already entered for this subject and exam!"

                    conn.close()

            except ValueError:
                message = "Please enter valid numeric marks!"

    conn = get_db_connection()

    student_list = conn.execute(
        "SELECT * FROM students ORDER BY name"
    ).fetchall()

    marks_list = conn.execute("""
        SELECT
            marks.id,
            students.roll_no,
            students.name,
            marks.exam_name,
            marks.subject,
            marks.marks_obtained,
            marks.max_marks
        FROM marks
        JOIN students
        ON marks.student_id = students.id
        ORDER BY marks.id DESC
    """).fetchall()

    conn.close()

    return render_template(
        "marks.html",
        students=student_list,
        records=marks_list,
        message=message
    )
#dashbord
@app.route("/dashboard")
@login_required
def dashboard():

    conn = get_db_connection()

    student_count = conn.execute(
        "SELECT COUNT(*) FROM students"
    ).fetchone()[0]

    marks_count = conn.execute(
        "SELECT COUNT(*) FROM marks"
    ).fetchone()[0]

    average = conn.execute("""
        SELECT COALESCE(
            ROUND(
                SUM(marks_obtained) * 100.0 /
                NULLIF(SUM(max_marks), 0), 2
            ), 0
        )
        FROM marks
    """).fetchone()[0]

    subject_data = conn.execute("""
        SELECT subject,
        ROUND(
            SUM(marks_obtained) * 100.0 /
            NULLIF(SUM(max_marks), 0), 2
        ) AS percentage
        FROM marks
        GROUP BY subject
    """).fetchall()

    pass_count = 0
    fail_count = 0

    conn.close()

    return render_template(
        "dashboard.html",
        student_count=student_count,
        marks_count=marks_count,
        average=average,
        subjects=[row["subject"] for row in subject_data],
        percentages=[row["percentage"] for row in subject_data],
        pass_count=pass_count,
        fail_count=fail_count
    )
# Student Result Management
@app.route("/results")
@login_required
def results():

    conn = get_db_connection()

    result_data = conn.execute("""
        SELECT
            students.id AS student_id,
            students.roll_no,
            students.name,
            marks.exam_name,
            SUM(marks.marks_obtained) AS total_obtained,
            SUM(marks.max_marks) AS total_maximum,
            MIN(
                marks.marks_obtained * 1.0 / marks.max_marks
            ) AS lowest_subject_ratio

        FROM marks

        JOIN students
        ON marks.student_id = students.id

        GROUP BY
            students.id,
            students.roll_no,
            students.name,
            marks.exam_name

        ORDER BY students.roll_no
    """).fetchall()

    conn.close()

    results_list = []

    for record in result_data:

        total = record["total_obtained"]
        maximum = record["total_maximum"]

        percentage = (total / maximum) * 100

        # Calculate grade
        if percentage >= 90:
            grade = "A+"
        elif percentage >= 80:
            grade = "A"
        elif percentage >= 70:
            grade = "B"
        elif percentage >= 60:
            grade = "C"
        elif percentage >= 50:
            grade = "D"
        elif percentage >= 40:
            grade = "E"
        else:
            grade = "F"

        # Pass requires at least 40% in every subject
        if record["lowest_subject_ratio"] >= 0.40:
            status = "PASS"
        else:
            status = "FAIL"

        results_list.append({
            "roll_no": record["roll_no"],
            "name": record["name"],
            "exam_name": record["exam_name"],
            "total": total,
            "maximum": maximum,
            "percentage": round(percentage, 2),
            "grade": grade,
            "status": status
        })

    return render_template(
        "results.html",
        results=results_list
    )

# =================================
# EXPORT STUDENTS TO EXCEL
# =================================

@app.route("/export_students")
@login_required
def export_students():

    conn = get_db_connection()

    cursor = conn.execute("SELECT * FROM students")

    students = cursor.fetchall()

    columns = [description[0] for description in cursor.description]

    conn.close()

    # Create Excel workbook
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Students"

    # Add column headings
    sheet.append(columns)

    # Add student records
    for student in students:
        sheet.append(list(student))

    # Save workbook in memory
    output = BytesIO()
    workbook.save(output)
    output.seek(0)

    return send_file(
        output,
        as_attachment=True,
        download_name="Student_Report.xlsx",
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

# =====================================
# EXPORT STUDENTS TO PDF
# =====================================

@app.route("/export_students_pdf")
@login_required
def export_students_pdf():

    conn = get_db_connection()

    cursor = conn.execute("SELECT * FROM students")

    students = cursor.fetchall()

    columns = [description[0] for description in cursor.description]

    conn.close()

    # Create PDF in memory
    output = BytesIO()

    pdf = SimpleDocTemplate(
        output,
        pagesize=landscape(A4)
    )

    elements = []

    styles = getSampleStyleSheet()

    # PDF heading
    elements.append(
        Paragraph("Student Management System Report", styles["Title"])
    )

    elements.append(Spacer(1, 20))

    # Table headings
    data = [columns]

    # Add student records
    for student in students:
        data.append([str(value) if value is not None else "" for value in student])

    # Create table
    table = Table(data, repeatRows=1)

    table.setStyle(TableStyle([

        ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),

        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),

        ("GRID", (0, 0), (-1, -1), 1, colors.black),

        ("ALIGN", (0, 0), (-1, -1), "CENTER"),

        ("PADDING", (0, 0), (-1, -1), 8),

        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.white, colors.lightgrey])

    ]))

    elements.append(table)

    pdf.build(elements)

    output.seek(0)

    return send_file(
        output,
        as_attachment=True,
        download_name="Student_Report.pdf",
        mimetype="application/pdf"
    )

# Login page
@app.route("/login", methods=["GET", "POST"])
def login():

    error = ""

    if request.method == "POST":

        username = request.form["username"].strip()
        password = request.form["password"]

        conn = get_db_connection()

        admin = conn.execute(
            "SELECT * FROM admins WHERE username = ?",
            (username,)
        ).fetchone()

        conn.close()

        if admin and check_password_hash(
            admin["password"], password
        ):

            session.clear()
            session["admin"] = admin["username"]

            return redirect(url_for("students"))

        else:
            error = "Invalid username or password!"

    return render_template("login.html", error=error)


# Logout
@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("login"))


# Home page
@app.route("/")
def home():
    return redirect(url_for("students"))


# Add, View and Search Students
@app.route("/students", methods=["GET", "POST"])
@login_required
def students():

    message = ""

    if request.method == "POST":

        roll_no = request.form["roll_no"].strip()
        name = request.form["name"].strip()
        email = request.form["email"].strip()
        branch = request.form["branch"].strip()
        semester = request.form["semester"].strip()
        phone = request.form["phone"].strip()

        error = validate_student(
            roll_no, name, email, semester, phone
        )

        if error:
            message = error

        else:
            conn = get_db_connection()

            try:
                conn.execute("""
                    INSERT INTO students
                    (roll_no, name, email, branch, semester, phone)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    roll_no, name, email,
                    branch, semester or None, phone
                ))

                conn.commit()
                message = "Student added successfully!"

            except sqlite3.IntegrityError:
                message = "Roll number already exists!"

            finally:
                conn.close()

    search = request.args.get("search", "").strip()

    conn = get_db_connection()

    student_list = conn.execute("""
        SELECT * FROM students
        WHERE roll_no LIKE ? OR name LIKE ?
        ORDER BY id DESC
    """, (
        "%" + search + "%",
        "%" + search + "%"
    )).fetchall()

    conn.close()

    return render_template(
        "students.html",
        students=student_list,
        message=message,
        search=search
    )



# =====================================
# EDIT STUDENT WITH VALIDATION
# =====================================

@app.route("/edit/<int:id>", methods=["GET", "POST"])
@login_required
def edit_student(id):

    conn = get_db_connection()

    student = conn.execute(
        "SELECT * FROM students WHERE id = ?", (id,)
    ).fetchone()

    conn.close()

    if student is None:
        return "Student not found", 404

    if request.method == "POST":

        roll_no = request.form["roll_no"].strip()
        name = request.form["name"].strip()
        email = request.form["email"].strip()
        branch = request.form["branch"].strip()
        semester = request.form["semester"].strip()
        phone = request.form["phone"].strip()

        # Validate student details
        error = validate_student(
            roll_no, name, email, semester, phone
        )

        if error:
            return render_template(
                "edit_student.html",
                student=student,
                message=error
            )

        conn = get_db_connection()

        try:
            conn.execute("""
                UPDATE students
                SET roll_no=?, name=?, email=?,
                    branch=?, semester=?, phone=?
                WHERE id=?
            """, (
                roll_no, name, email,
                branch, semester or None, phone, id
            ))

            conn.commit()

            conn.close()

            return redirect(url_for("students"))

        except sqlite3.IntegrityError:

            conn.close()

            return render_template(
                "edit_student.html",
                student=student,
                message="This roll number already exists!"
            )

    return render_template(
        "edit_student.html",
        student=student
    )

# Delete Student
@app.route("/delete/<int:id>", methods=["POST"])
@login_required
def delete_student(id):

    conn = get_db_connection()

    conn.execute(
        "DELETE FROM students WHERE id = ?", (id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("students"))



# =====================================
# SECURE CSV STUDENT IMPORT
# =====================================

@app.route("/import_students", methods=["GET", "POST"])
@login_required
def import_students():

    message = ""

    if request.method == "POST":

        uploaded_file = request.files.get("file")

        if not uploaded_file or not uploaded_file.filename:
            message = "Please select a CSV file."

        elif not uploaded_file.filename.lower().endswith(".csv"):
            message = "Only CSV files are allowed!"

        else:
            try:
                content = uploaded_file.read().decode("utf-8-sig")

                reader = csv.DictReader(io.StringIO(content))

                required_columns = [
                    "roll_no", "name", "email",
                    "branch", "semester", "phone"
                ]

                if not reader.fieldnames or not all(
                    column in reader.fieldnames
                    for column in required_columns
                ):
                    message = "Invalid CSV columns!"

                else:
                    conn = get_db_connection()

                    imported = 0
                    skipped = 0
                    total = 0

                    try:
                        for row in reader:

                            total += 1

                            if total > 500:
                                message = "Maximum 500 records allowed per upload!"
                                break

                            roll_no = (row.get("roll_no") or "").strip()
                            name = (row.get("name") or "").strip()
                            email = (row.get("email") or "").strip()
                            branch = (row.get("branch") or "").strip()
                            semester_text = (row.get("semester") or "").strip()
                            phone = (row.get("phone") or "").strip()

                            if not roll_no or not name:
                                skipped += 1
                                continue

                            if len(roll_no) > 50 or len(name) > 100:
                                skipped += 1
                                continue

                            if email and not re.fullmatch(
                                r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
                                email
                            ):
                                skipped += 1
                                continue

                            if semester_text:
                                if not semester_text.isdigit():
                                    skipped += 1
                                    continue

                                semester = int(semester_text)

                                if semester < 1 or semester > 8:
                                    skipped += 1
                                    continue
                            else:
                                semester = None

                            if phone and not re.fullmatch(r"[0-9]{10}", phone):
                                skipped += 1
                                continue

                            cursor = conn.execute("""
                                INSERT OR IGNORE INTO students
                                (roll_no, name, email, branch, semester, phone)
                                VALUES (?, ?, ?, ?, ?, ?)
                            """, (
                                roll_no, name, email,
                                branch, semester, phone
                            ))

                            if cursor.rowcount > 0:
                                imported += 1
                            else:
                                skipped += 1

                        conn.commit()

                        if total > 500:
                            message = "Upload stopped. Maximum 500 records allowed. Please upload a smaller CSV file."
                        else:
                            message = (
                                f"Import completed! {imported} students added, "
                                f"{skipped} rows skipped."
                            )

                    finally:
                        conn.close()

            except UnicodeDecodeError:
                message = "Invalid file encoding. Please use UTF-8 CSV."

            except csv.Error:
                message = "CSV file format is incorrect."

    return render_template(
        "import_students.html",
        message=message
    )

if __name__ == "__main__":
    app.run(debug=True)
