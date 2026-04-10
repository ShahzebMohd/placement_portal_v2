from extensions import db

class CompanyProfile(db.Model):
    __tablename__ = "company_profiles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), unique=True, nullable=False)
    company_name = db.Column(db.String(150), nullable=False)
    hr_name = db.Column(db.String(120))
    website = db.Column(db.String(255))
    description = db.Column(db.Text)
    approval_status = db.Column(db.String(20), default="pending")

    user = db.relationship("User", backref=db.backref("company_profile", uselist=False))

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "company_name": self.company_name,
            "hr_name": self.hr_name,
            "website": self.website,
            "description": self.description,
            "approval_status": self.approval_status
        }
