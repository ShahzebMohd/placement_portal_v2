from datetime import datetime
from extensions import db

class Application(db.Model):
    __tablename__ = "applications"

    id = db.Column(db.Integer, primary_key=True)
    student_user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    drive_id = db.Column(db.Integer, db.ForeignKey("drives.id"), nullable=False)
    application_date = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), default="applied")  # applied, shortlisted, selected, rejected
    remarks = db.Column(db.String(255))

    __table_args__ = (
        db.UniqueConstraint("student_user_id", "drive_id", name="unique_student_drive_application"),
    )

    student = db.relationship("User", backref=db.backref("applications", lazy=True))
    drive = db.relationship("Drive", backref=db.backref("applications", lazy=True))

    def to_dict(self):
        return {
            "id": self.id,
            "student_user_id": self.student_user_id,
            "drive_id": self.drive_id,
            "application_date": self.application_date.isoformat() if self.application_date else None,
            "status": self.status,
            "remarks": self.remarks
        }
