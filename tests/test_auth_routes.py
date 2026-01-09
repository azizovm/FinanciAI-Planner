from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.main import app  # Import your FastAPI app
from src.db.session import get_db
from src.db.models import Base

SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base.metadata.create_all(bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

def test_signup_and_login_flow():
    fake_email = "testuser_auth@example.com"
    fake_password = "securePassword123"

    print("\n🧪 Testing Signup...")
    signup_payload = {
        "email": fake_email,
        "password": fake_password,
        "full_name": "Test User"
    }
    response = client.post("/auth/signup", json=signup_payload)

    assert response.status_code == 201
    data = response.json()
    assert data["message"] == "User created successfully"
    assert "user_id" in data
    print("✅ Signup Successful")

    print("🧪 Testing Login (Correct Password)...")
    login_payload = {
        "email": fake_email,
        "password": fake_password
    }
    login_response = client.post("/auth/login", json=login_payload)

    assert login_response.status_code == 200
    token_data = login_response.json()
    assert "access_token" in token_data
    assert token_data["token_type"] == "bearer"
    print("✅ Login Successful - Token Received")

    print("🧪 Testing Login (Wrong Password)...")
    bad_payload = {
        "email": fake_email,
        "password": "wrongpassword"
    }
    bad_response = client.post("/auth/login", json=bad_payload)

    assert bad_response.status_code == 401
    assert bad_response.json()["detail"] == "Incorrect email or password"
    print("✅ Security Check Successful - Access Denied")

    pass