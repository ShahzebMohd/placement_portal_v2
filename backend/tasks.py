import os
import csv
from datetime import datetime
from collections import Counter

from celery import shared_task

from models.application import Application
from models.drive import Drive


@shared_task(name="tasks.add_numbers")
def add_numbers(a, b):
    return a + b


@shared_task(name="tasks.export_student_applications_csv")
def export_student_applications_csv(student_user_id):
    base_dir = os.getcwd()
    export_dir = os.path.join(base_dir, "exports")
    os.makedirs(export_dir, exist_ok=True)

    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    filename = f"applications_{student_user_id}_{timestamp}.csv"
    filepath = os.path.join(export_dir, filename)

    applications = Application.query.filter_by(
        student_user_id=student_user_id
    ).order_by(Application.id.desc()).all()

    with open(filepath, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(
            ["Application ID", "Job Title", "Status", "Remarks", "Application Date"]
        )

        for application in applications:
            drive = application.drive
            writer.writerow(
                [
                    application.id,
                    drive.job_title if drive else "",
                    application.status,
                    application.remarks or "",
                    application.application_date.isoformat()
                    if application.application_date
                    else "",
                ]
            )

    return filename


@shared_task(name="tasks.generate_monthly_report")
def generate_monthly_report():
    now = datetime.now()
    month_label = now.strftime("%B %Y")
    file_stamp = now.strftime("%Y_%m")

    report_dir = os.path.join(os.getcwd(), "reports")
    os.makedirs(report_dir, exist_ok=True)

    drives = Drive.query.all()
    applications = Application.query.all()

    total_drives = len(drives)
    total_applications = len(applications)
    shortlisted_count = sum(1 for a in applications if a.status == "shortlisted")
    selected_count = sum(1 for a in applications if a.status == "selected")
    rejected_count = sum(1 for a in applications if a.status == "rejected")

    company_counter = Counter()
    for drive in drives:
        if drive.company and getattr(drive.company, "company_name", None):
            company_counter[drive.company.company_name] += 1

    top_companies = company_counter.most_common(5)

    rows_html = "".join(
        f"<tr><td>{company}</td><td>{count}</td></tr>"
        for company, count in top_companies
    )

    html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Monthly Placement Report - {month_label}</title>
    <style>
        body {{
            font-family: Arial, sans-serif;
            margin: 40px;
            background: #f8f9fa;
            color: #212529;
        }}
        .container {{
            max-width: 900px;
            margin: auto;
            background: white;
            padding: 30px;
            border-radius: 12px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.08);
        }}
        h1, h2 {{
            color: #0d6efd;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin-top: 20px;
        }}
        th, td {{
            border: 1px solid #dee2e6;
            padding: 10px;
            text-align: left;
        }}
        th {{
            background: #e9ecef;
        }}
        .stats {{
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 16px;
            margin-top: 20px;
            margin-bottom: 20px;
        }}
        .card {{
            background: #f1f3f5;
            padding: 16px;
            border-radius: 10px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>Monthly Placement Report</h1>
        <p><strong>Month:</strong> {month_label}</p>

        <div class="stats">
            <div class="card"><strong>Total Drives:</strong> {total_drives}</div>
            <div class="card"><strong>Total Applications:</strong> {total_applications}</div>
            <div class="card"><strong>Shortlisted:</strong> {shortlisted_count}</div>
            <div class="card"><strong>Selected:</strong> {selected_count}</div>
            <div class="card"><strong>Rejected:</strong> {rejected_count}</div>
        </div>

        <h2>Top Companies by Drive Count</h2>
        <table>
            <thead>
                <tr>
                    <th>Company</th>
                    <th>Drives Posted</th>
                </tr>
            </thead>
            <tbody>
                {rows_html}
            </tbody>
        </table>
    </div>
</body>
</html>
"""

    filename = f"monthly_report_{file_stamp}.html"
    filepath = os.path.join(report_dir, filename)

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(html)

    return filename
