
import os

from database import SessionLocal
from models import User
from security import hash_password

db = SessionLocal()

try:
    admin_email = os.getenv("ADMIN_EMAIL")
    admin_password = os.getenv("ADMIN_PASSWORD")

    if not admin_email or not admin_password:
        raise ValueError(
            "Set ADMIN_EMAIL and ADMIN_PASSWORD "
            "as environment variables before running."
        )

    if len(admin_password) < 12:
        raise ValueError("Admin password must be at least 12 characters.")

    existing_admin = db.query(User).filter(
        User.email == admin_email.lower()
    ).first()

    if existing_admin:
        existing_admin.role = "admin"
        existing_admin.hashed_password = hash_password(admin_password)
        print("Existing account updated as admin.")
    else:
        admin = User(
            name="Krikbuzz Admin",
            email=admin_email.lower(),
            hashed_password=hash_password(admin_password),
            role="admin"
        )

        db.add(admin)
        print("Admin account created.")

    db.commit()
    print("Admin setup completed successfully.")

finally:
    db.close()
