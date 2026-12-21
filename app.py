from flask import Flask, render_template, request, redirect, url_for, flash
import csv
import io
from pathlib import Path

app = Flask(__name__)
app.secret_key = "change-this-secret-key"
DATA_FILE = Path(__file__).parent / "data" / "students.csv"

def calculate_risk(student):
    """Return an explainable 0-100 risk score and the reasons behind it."""
    score = 0.0
    reasons = []

    attendance = float(student.get("attendance", 0))
    marks = float(student.get("average_marks", 0))
    assignments = float(student.get("assignment_completion", 0))
    backlogs = int(student.get("backlogs", 0))
    previous_marks = float(student.get("previous_marks", marks))

    if attendance < 75:
        points = min((75 - attendance) * 1.15, 30)
        score += points
        reasons.append(f"Attendance is below 75% ({attendance:g}%).")

    if marks < 65:
        points = min((65 - marks) * 0.5, 25)
        score += points
        reasons.append(f"Average marks are below 65 ({marks:g}).")

    if assignments < 70:
        points = min((70 - assignments) * 0.30, 21)
        score += points
        reasons.append(f"Assignment completion is below 70% ({assignments:g}%).")

    if backlogs:
        points = min(backlogs * 11, 22)
        score += points
        reasons.append(f"{backlogs} active backlog(s) recorded.")

    if previous_marks - marks >= 10:
        points = min((previous_marks - marks) * 0.35, 12)
        score += points
        reasons.append("Marks have dropped by 10 or more points.")

    score = round(min(score, 100), 1)
    if score < 25:
        level = "LOW"
    elif score < 45:
        level = "MEDIUM"
    elif score < 65:
        level = "HIGH"
    else:
        level = "CRITICAL"

    return score, level, reasons

def load_students():
    if not DATA_FILE.exists():
        return []
    with DATA_FILE.open(newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    for student in rows:
        student["risk_score"], student["risk_level"], student["reasons"] = calculate_risk(student)
    return rows

@app.route("/")
def dashboard():
    students = load_students()
    counts = {level: sum(s["risk_level"] == level for s in students)
              for level in ("LOW", "MEDIUM", "HIGH", "CRITICAL")}
    average = round(sum(s["risk_score"] for s in students) / len(students), 1) if students else 0
    return render_template("dashboard.html", students=students, counts=counts, average=average)

@app.route("/student/<student_id>")
def student_detail(student_id):
    student = next((s for s in load_students() if s["student_id"] == student_id), None)
    if student is None:
        flash("Student not found.")
        return redirect(url_for("dashboard"))
    return render_template("student.html", student=student)

@app.route("/upload", methods=["POST"])
def upload():
    uploaded = request.files.get("file")
    if not uploaded or not uploaded.filename.lower().endswith(".csv"):
        flash("Please choose a CSV file.")
        return redirect(url_for("dashboard"))
    try:
        content = uploaded.stream.read().decode("utf-8-sig")
        reader = csv.DictReader(io.StringIO(content))
        required = {"student_id", "name", "department", "semester", "attendance",
                    "average_marks", "assignment_completion", "backlogs", "previous_marks"}
        if not required.issubset(set(reader.fieldnames or [])):
            raise ValueError("CSV is missing one or more required columns.")
        rows = list(reader)
        for row in rows:
            calculate_risk(row)  # Validate numeric fields before saving.
        DATA_FILE.parent.mkdir(exist_ok=True)
        with DATA_FILE.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=list(required))
            writer.writeheader()
            writer.writerows(rows)
        flash(f"Imported {len(rows)} student record(s).")
    except (UnicodeDecodeError, ValueError, TypeError) as error:
        flash(f"Could not import CSV: {error}")
    return redirect(url_for("dashboard"))

if __name__ == "__main__":
    app.run(debug=True)
