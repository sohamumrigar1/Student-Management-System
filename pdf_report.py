
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
import os

def generate_student_report(student, marks):

    os.makedirs("reports", exist_ok=True)

    filename = f"reports/student_{student[0]}.pdf"

    pdf = canvas.Canvas(filename, pagesize=A4)

    pdf.setFont("Helvetica-Bold", 20)
    pdf.drawString(150, 800, "STUDENT REPORT")

    pdf.setFont("Helvetica", 12)

    pdf.drawString(50, 750, f"Roll Number: {student[0]}")
    pdf.drawString(50, 720, f"Name: {student[1]}")

    y = 670
    total = 0

    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawString(50, y, "Subject-wise Marks")

    y -= 35
    pdf.setFont("Helvetica", 12)

    for subject, mark in marks.items():
        pdf.drawString(50, y, f"{subject}: {mark}")
        total += mark
        y -= 25

    percentage = total / len(marks) if marks else 0

    pdf.drawString(50, y - 20, f"Total Marks: {total}")
    pdf.drawString(50, y - 45, f"Percentage: {percentage:.2f}%")

    status = "PASS" if percentage >= 40 else "FAIL"

    pdf.drawString(50, y - 70, f"Result: {status}")

    pdf.save()

    return filename
