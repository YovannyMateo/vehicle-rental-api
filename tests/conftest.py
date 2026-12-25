from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base

from app.models.user import User
from app.models.vehicle import Vehicle
from app.models.rental import Rental

import pytest

from fastapi.testclient import TestClient

from app.main import app
from app.database import get_db


TEST_DATABASE_URL = "sqlite:///./test.db"

engine_test = create_engine(TEST_DATABASE_URL)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine_test
)


Base.metadata.create_all(bind=engine_test)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        
app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)

import pytest


@pytest.fixture(scope="function", autouse=True)

def setup_database():

    Base.metadata.drop_all(bind=engine_test)

    Base.metadata.create_all(bind=engine_test)

    yield

    Base.metadata.drop_all(bind=engine_test)
    
    
def make_test_admin(username: str):

    db = TestingSessionLocal()

    try:
        user = db.query(User).filter(
            User.username == username
        ).first()

        if not user:
            raise ValueError(
                f"Test user '{username}' not found"
            )

        user.role = "admin"

        db.commit()

    finally:
        db.close()