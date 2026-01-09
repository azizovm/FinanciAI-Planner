import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from src.main import app
from src.db.session import get_db
from src.db.models import Base

engine = create_engine("sqlite:///:memory:", connect_args= {"check_same_thread": False}, poolclass= StaticPool)
TestingSessionLocal = sessionmaker(autocommit= False, autoflush= False, bind= engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

@pytest.fixture(autouse=True)
def setup_database():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)

def test_signup():
    print("\nTest1: Signup.")
    user_profile = {
        "email": "newuser@example.com",
        "password": "password123",
        "full_name": "New User"
    }

    response = client.post("/auth/signup", json=user_profile)
    assert response.status_code == 201
    data = response.json()

    assert "user_id" in data

def test_login():
    print("\nTest 2: Login")

    email = "John_doe@example.com"
    password = "securePassword123."

    client.post("/auth/signup", json={"email": email, "password": password, "full_name": "John Doe"})
    response = client.post("/auth/login", json={"email": email, "password": password})

    assert response.status_code == 200
    token_data = response.json()
    assert "access_token" in token_data
    assert token_data["token_type"] == "bearer"


def test_login_wrong_pwd():
    print("\nTest 3: Login with Wrong Password")

    email = "John_Doe@example.com"
    real_password = "password123."
    client.post("/auth/signup", json={"email": email, "password": real_password, "full_name": "John Doe"})

    response = client.post("/auth/login", json={"email": email, "password": "password123"})

    assert response.status_code == 401

def test_signup_duplicate():
    print("\nTest4: Signup with Duplicate e-mail")

    user_profile = {
        "email": "John_Doe@example.com",
        "password": "password123.",
        "full_name": "John Doe"
    }

    client.post("/auth/signup", json=user_profile)
    response = client.post("/auth/signup", json=user_profile)

    assert response.status_code == 400

def test_login_non_existent():
    print("\nTest 5: Login with Non-existent User")

    response = client.post("/auth/login", json={"email": "ghost@example.com", "password": "any"})

    assert response.status_code == 401