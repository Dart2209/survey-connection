import getpass
import os

from sqlalchemy import select

from app.core.database import Base, SessionLocal, engine
from app.core.security import hash_password
from app.models import User


Base.metadata.create_all(bind=engine)
db = SessionLocal()
try:
    email = os.getenv("SUPER_ADMIN_EMAIL", "admin").strip().lower()
    password = os.getenv("SUPER_ADMIN_PASSWORD", "Admin123!")
    existing = db.scalar(select(User).where(User.email == email))
    if existing:
        existing.full_name = "Super Administrator"
        existing.password_hash = hash_password(password)
        existing.role = "SUPER_ADMIN"
        existing.account_status = "ACTIVE"
        db.commit()
        print("Super Admin credentials updated")
    else:
        db.add(User(email=email, full_name="Super Administrator", password_hash=hash_password(password), role="SUPER_ADMIN", account_status="ACTIVE"))
        db.commit()
        print("Super Admin created securely")
finally:
    db.close()
