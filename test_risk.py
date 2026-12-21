import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app import calculate_risk

def test_low_risk_student():
    student = {"attendance": 95, "average_marks": 90, "assignment_completion": 100,
               "backlogs": 0, "previous_marks": 88}
    score, level, reasons = calculate_risk(student)
    assert score == 0
    assert level == "LOW"
    assert reasons == []

def test_risk_score_is_bounded():
    student = {"attendance": 0, "average_marks": 0, "assignment_completion": 0,
               "backlogs": 10, "previous_marks": 100}
    score, level, reasons = calculate_risk(student)
    assert 0 <= score <= 100
    assert level == "CRITICAL"
    assert reasons
