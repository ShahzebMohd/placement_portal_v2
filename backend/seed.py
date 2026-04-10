from app import create_app
from extensions import db, bcrypt
from models.user import User

app = create_app()

with app.app_context():
    admin_email = "admin@placement.com"
    existing_admin = User.query.filter_by(email=admin_email).first()

    if not existing_admin:
        admin = User(
            full_name="Admin",
            email=admin_email,
            password_hash=bcrypt.generate_password_hash("admin123").decode("utf-8"),
            role="admin"
        )
        db.session.add(admin)
        db.session.commit()
        print("Admin created successfully.")
    else:
        print("Admin already exists.")
