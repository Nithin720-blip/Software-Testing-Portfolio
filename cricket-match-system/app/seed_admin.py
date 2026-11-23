import sys
import os
import argparse
from passlib.context import CryptContext
from app.config import settings
from app.database import SessionLocal, init_db, engine
from app.models.user import User, UserRole

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def seed_admin(username: str = None, email: str = None, password: str = None, db: SessionLocal = None):
    """
    Secure CLI script to provision the system administrator account.
    Public registration as ADMIN is prohibited; this CLI is the sole provisioning mechanism.
    Can also accept an active db session (e.g. from an isolated test suite).
    """
    admin_user = username or settings.ADMIN_USERNAME
    admin_email = email or settings.ADMIN_EMAIL
    admin_pass = password or settings.ADMIN_PASSWORD

    close_session = False
    if db is None:
        init_db()
        db = SessionLocal()
        close_session = True

    try:
        existing_user = db.query(User).filter(
            (User.username == admin_user) | (User.email == admin_email)
        ).first()

        if existing_user:
            if existing_user.role != UserRole.ADMIN:
                existing_user.role = UserRole.ADMIN
                existing_user.hashed_password = hash_password(admin_pass)
                db.commit()
                print(f"[SUCCESS] Updated existing user '{existing_user.username}' to ADMIN role.")
            else:
                print(f"[INFO] Admin user '{admin_user}' already exists in database. No change needed.")
            return

        hashed_pw = hash_password(admin_pass)
        admin = User(
            username=admin_user,
            email=admin_email,
            hashed_password=hashed_pw,
            role=UserRole.ADMIN
        )
        db.add(admin)
        db.commit()
        db.refresh(admin)
        print(f"[SUCCESS] Admin account created successfully!")
        print(f"          Username : {admin.username}")
        print(f"          Email    : {admin.email}")
        print(f"          Role     : {admin.role.value}")
    except Exception as e:
        db.rollback()
        print(f"[ERROR] Failed to seed admin: {e}", file=sys.stderr)
        if close_session:
            sys.exit(1)
        raise e
    finally:
        if close_session:
            db.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Secure CLI script to seed Initial System Administrator")
    parser.add_argument("--username", help="Admin username (default from .env)")
    parser.add_argument("--email", help="Admin email (default from .env)")
    parser.add_argument("--password", help="Admin password (default from .env)")
    args = parser.parse_args()

    seed_admin(username=args.username, email=args.email, password=args.password)
