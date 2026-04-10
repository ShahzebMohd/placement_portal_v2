from extensions import db

class StudentProfile(db.Model):
    __tablename__ = "student_profiles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), unique=True, nullable=False)
    branch = db.Column(db.String(100))
    cgpa = db.Column(db.Float)
    passing_year = db.Column(db.Integer)
    phone = db.Column(db.String(20))
    skills = db.Column(db.Text)
    resume_path = db.Column(db.String(255))

    user = db.relationship("User", backref=db.backref("student_profile", uselist=False))

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "branch": self.branch,
            "cgpa": self.cgpa,
            "passing_year": self.passing_year,
            "phone": self.phone,
            "skills": self.skills,
            "resume_path": self.resume_path
        }
