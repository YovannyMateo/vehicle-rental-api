from getpass import getpass

from app.database import SessionLocal
from app.models.user import User
from app.auth import hash_password


def create_first_admin():

    db = SessionLocal()

    try:
        existing_admin = db.query(User).filter(
            User.role == "admin"
        ).first()

        if existing_admin:
            print("An administrator already exists.")
            return
        
        username = input("Username: ").strip()

        password = getpass("Password: ")
        
        if not username or not password:
            print("Username and password are required.")
            return
        
        existing_user = db.query(User).filter(
            User.username == username
        ).first()

        if existing_user:
            print("Username already exists.")
            return
        
        new_admin = User(
            username=username,
            password=hash_password(password),
            role="admin"
        )

        db.add(new_admin)
        db.commit()

        print("Administrator created successfully.")

    finally:
        db.close()
        
        
if __name__ == "__main__":
    create_first_admin()