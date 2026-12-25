from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

import create_admin

from app.database import Base
from app.models.user import User
from app.auth import verify_password


def test_create_first_admin(tmp_path, monkeypatch):

    test_db = tmp_path / "admin_test.db"

    test_engine = create_engine(
        f"sqlite:///{test_db}"
    )

    TestingSessionLocal = sessionmaker(bind=test_engine)

    Base.metadata.create_all(bind=test_engine)
    
    monkeypatch.setattr(
        create_admin,
        "SessionLocal",
        TestingSessionLocal
    )
    
    monkeypatch.setattr(
        "builtins.input",
        lambda _: "admin_test"
    )

    monkeypatch.setattr(
        create_admin,
        "getpass",
        lambda _: "TestPassword123!"
    )

    create_admin.create_first_admin()

    db = TestingSessionLocal()

    try:
        admins = db.query(User).filter(
            User.role == "admin"
        ).all()

        assert len(admins) == 1
        assert admins[0].username == "admin_test"
        assert admins[0].role == "admin"
        assert admins[0].password != "TestPassword123!"        
        assert verify_password(
            "TestPassword123!",
            admins[0].password
        )

        assert not verify_password(
            "WrongPassword123!",
            admins[0].password
        )
        
    finally:
        db.close()
        
    create_admin.create_first_admin()

    db = TestingSessionLocal()

    try:
        admins = db.query(User).filter(
            User.role == "admin"
        ).all()

        assert len(admins) == 1

    finally:
        db.close()