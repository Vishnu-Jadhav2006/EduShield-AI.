# EduShield AI — Explainable Student Risk Dashboard

EduShield AI is a small Flask application that helps educators review academic indicators using transparent, rule-based risk scoring. It shows the factors contributing to each student's score instead of presenting an unexplained prediction.

> **Important:** This project is an educational prototype. It does not use machine learning, does not establish a student's future, and must not be used as the sole basis for academic decisions.

## Features

- Dashboard with student records and risk-level counts
- Explainable 0–100 risk score
- Individual student profile with contributing factors
- CSV import for your own sample dataset
- Sample data included
- Basic automated tests for the scoring function

## Run locally

Requires Python 3.10 or newer.

```bash
python -m venv .venv
```

Activate the environment:

**Windows PowerShell**
```powershell
.venv\Scripts\Activate.ps1
```

**macOS / Linux**
```bash
source .venv/bin/activate
```

Install dependencies and start the app:

```bash
python -m pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5000` in your browser.

## CSV format

The uploaded CSV must contain these columns:

```text
student_id,name,department,semester,attendance,average_marks,assignment_completion,backlogs,previous_marks
```

A sample file is available at `data/students.csv`. Importing a CSV replaces the current local sample dataset.

## Risk scoring rules

The score is capped at 100. The application adds points for selected indicators:

| Indicator | Rule |
|---|---|
| Attendance | Below 75%: `(75 - attendance) × 1.15`, capped at 30 |
| Average marks | Below 65: `(65 - average_marks) × 0.5`, capped at 25 |
| Assignment completion | Below 70%: `(70 - completion) × 0.30`, capped at 21 |
| Backlogs | 11 points per backlog, capped at 22 |
| Marks decline | If previous marks exceed current marks by at least 10: `(decline) × 0.35`, capped at 12 |

Risk bands:

- **LOW:** 0–24.9
- **MEDIUM:** 25–44.9
- **HIGH:** 45–64.9
- **CRITICAL:** 65–100

These thresholds are prototype settings, not validated educational or clinical measures.

## Run tests

```bash
python -m pip install pytest
python -m pytest
```

## Privacy and security notes

- Use fictional or properly authorized data when testing.
- Do not upload identifiable student records to a public repository.
- The included secret key is for local demonstration only. Set a secure secret key and disable debug mode before any deployment.
- This prototype has no authentication or access-control system and is not production-ready.

## Contributing

Issues and pull requests are welcome. For substantial changes, open an issue first to discuss the proposed improvement. Add or update tests when changing risk-scoring behavior.

## License

MIT. See [LICENSE](LICENSE).
