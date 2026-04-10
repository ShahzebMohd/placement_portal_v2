from datetime import datetime
from extensions import db

class Drive(db.Model):
    __tablename__ = "drives"

    id = db.Column(db.Integer, primary_key=True)
    company_user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    job_title = db.Column(db.String(150), nullable=False)
    job_description = db.Column(db.Text, nullable=False)
    branch_criteria = db.Column(db.String(255))
    min_cgpa = db.Column(db.Float)
    passing_year = db.Column(db.Integer)
    salary = db.Column(db.String(120), nullable=True)
    location = db.Column(db.String(120), nullable=True)
    application_deadline = db.Column(db.String(50))
    status = db.Column(db.String(20), default="pending")  # pending, approved, rejected, closed
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    company = db.relationship("User", backref=db.backref("drives", lazy=True))

    def to_dict(self):
        return {
            "id": self.id,
            "company_user_id": self.company_user_id,
            "job_title": self.job_title,
            "job_description": self.job_description,
            "branch_criteria": self.branch_criteria,
            "min_cgpa": self.min_cgpa,
            "passing_year": self.passing_year,
            "salary": self.salary,
            "location": self.location,
            "application_deadline": self.application_deadline,
            "status": self.status,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }
