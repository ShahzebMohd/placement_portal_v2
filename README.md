# Placement Portal System

A full-stack placement management web application built with **Flask** and **Vue.js** for managing students, companies, placement drives, applications, approvals, resume viewing, and monthly reporting.

## Overview

This project streamlines the campus placement workflow by supporting three user roles: **admin**, **company**, and **student**. The application includes company registration and approval, drive creation and approval, student applications, company-side candidate review, resume access, status updates, blacklist controls, search features, and monthly report generation.

## Features

### Admin
- View registered students and companies, including pending company applications.
- Approve or reject company registrations and pending placement drives.
- Search students and companies from the dashboard.
- View student applications and resumes.
- Blacklist or unblacklist students and companies.
- Generate monthly reports asynchronously.

### Company
- Create and update company profile information.
- Create placement drives after admin approval.
- View applications for company drives.
- Open student profile details before taking a decision.
- View student resumes through a company-authorized route.
- Update application status to shortlisted, selected, or rejected.

### Student
- Browse approved drives.
- View complete drive details before applying.
- Apply to placement drives.
- Maintain student profile and resume information.
- Track application status updates in the dashboard.

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | Vue.js  |
| Backend | Flask  |
| Database | SQLAlchemy-based relational database workflow  |
| Async Tasks | Celery for report generation and CSV export  |
| Authentication | JWT-based protected routes  |

## Core Workflow

1. Company registers and submits profile for approval.
2. Admin reviews and approves the company.
3. Company creates a drive, which is initially pending.
4. Admin approves the drive.
5. Student views the drive details and applies.
6. Company reviews student details and resume, then updates status.
7. Student sees the updated application outcome in the dashboard.

## Project Structure

```text
placement_portal_v2/
├── backend/
│   ├── app.py
│   ├── extensions.py
│   ├── routes/
│   ├── models/
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── views/
│   │   ├── router/
│   │   └── api.js
│   ├── package.json
│   └── vite.config.js
└── README.md
```

Adjust the exact folder names if your local structure differs.

## Setup Instructions

### Backend

1. Create and activate a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Configure environment variables if used for JWT, database, Celery, or mail.
4. Run the Flask server:

```bash
python app.py
```

### Frontend

1. Move to the frontend folder.
2. Install dependencies:

```bash
npm install
```

3. Start the Vue development server:

```bash
npm run dev
```

### Optional Celery Worker

If monthly reports or async CSV export are enabled through Celery, start the worker separately.

```bash
celery -A app.celery worker --loglevel=info
```

## Test Credentials

Add your evaluator-ready credentials here before submission:

```text
Admin:
Email: admin@example.com
Password: ********

Company:
Email: company@example.com
Password: ********

Student:
Email: student@example.com
Password: ********
```

## Demonstration Flow

Use this sequence during evaluation or demo recording:[1]

1. Login as admin and show pending companies.
2. Approve a company.
3. Login as company and create a drive.
4. Login as admin and approve the drive.
5. Login as student and apply to the drive.
6. Login as company and review student profile and resume.
7. Update application status.
8. Login as student and show updated status.
9. Generate monthly report if required.

## Submission Checklist

- Final code pushed to GitHub.[2][3]
- README updated with setup steps and credentials.[2][3]
- Screenshots added if required.[2]
- Project report included.[4]
- Demo video link added if required.[5]
- Unnecessary files such as `node_modules`, `venv`, and cache folders removed from submission archive.[2]

## Known Notes

- Company drive creation is restricted until admin approval.
- Resume viewing uses protected authenticated routes, so frontend access is handled through authorized fetch requests rather than direct public file links.[6]
- Monthly reports and CSV export may require the worker process to be running, depending on your local configuration.
