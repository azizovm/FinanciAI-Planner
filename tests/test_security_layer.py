import sys
import os
import json
import pytest
import re
from datetime import timedelta, datetime, timezone
from jose import jwt
from fastapi.testclient import TestClient
from src.main import app
from security.encryption import encryption_service
from security.anonymizer import AnonymizerService
from security.auth import auth_service
from services.llm_interface import LLMInterface
from security.secure_logger import security_logger

sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

client = TestClient(app)

class MockMessage:
    def __init__(self, content):
        self.content = content

class MockChoice:
    def __init__(self, message):
        self.message = message

class MockResponse:
    def __init__(self, content):
        self.choices = [MockChoice(MockMessage(content))]

class MockOpenAIClient:
    def __init__(self):
        self.chat = self
        self.completions = self

    def create(self, messages, response_format=None, **kwargs):
        user_content = messages[1]['content']
        token_match = re.search(r"USER_[a-f0-9-]{8}", user_content)
        user_token = token_match.group(0) if token_match else "USER_UNKNOWN"

        print(f"\n[MOCK LLM] Received: {user_content[:50]}")
        print(f"[MOCK LLM] Found Token: {user_token}")

        fake_response_json = json.dumps({
            "user_id": 1,
            "title": f"Financial Plan for {user_token}",
            "description": "Stop buying so much coffee.",
            "category": "mock_test",
            "target_amount": 10000.0,
            "current_amount": 250.0,
            "target_date": "2026-01-07T11:27:00",
            "priority": "high",
            "monthly_contribution": 100.0,
            "advice_notes": f"Hey {user_token}, this is a test response. Educational purposes only — not financial advice."
        })

        return MockResponse(fake_response_json)

def test_anonymizer_pii_stripping():
    print("\nTest 1: Anonymizing PII and Removal of Unnecessary Metadata")
    anonymizer = AnonymizerService()

    raw_data = {
        "user_id": 1,
        "name": "John Doe",
        "title": "Surgery Fund for John Doe",
        "description": "Call 555-0199.",
        "notes": "Email john_doe@test.com",
    }

    clean_data = anonymizer.anonymize_user_profile(raw_data)

    assert "user_id" not in clean_data, "user_id should be removed"
    assert "John Doe" not in clean_data.get("title", ""), "Name in title not masked"
    assert "John Doe" not in clean_data.get("name", ""), "Name field not masked"
    assert "USER_" in clean_data.get("title", ""), "Should replace name with USER_ token"
    assert "[EMAIL ANONYMIZED]" in clean_data.get("notes", ""), "Email not masked"
    assert "[PHONE ANONYMIZED]" in clean_data.get("description", ""), "Phone not masked"

def test_encryption_decryption():
    print("\nTest 2: Encryption/Decryption")
    sensitive_info = "263385384745268"

    encrypted_text = encryption_service.encrypt_data(sensitive_info)
    assert encrypted_text != sensitive_info

    decrypted_text = encryption_service.decrypt_data(encrypted_text)
    assert decrypted_text == sensitive_info

def test_pwd_hashing():
    print("\nTest 3: Password Hashing")
    original_pwd = "securePassword123."
    hashed_pwd = auth_service.get_password_hash(original_pwd)

    assert hashed_pwd != original_pwd
    assert auth_service.verify_password(original_pwd, hashed_pwd) == True
    assert auth_service.verify_password("securePassword123", hashed_pwd) == False


def test_token_generation_expiry():
    print("\nTest 4 Token Generation/Expiry")
    user_data = {"sub": "test_user_id"}

    token = auth_service.create_access_token(user_data)
    decoded = auth_service.decode_access_token(token)
    assert decoded["sub"] == "test_user_id"

    expired_data = user_data.copy()
    expired_data["exp"] = datetime.now(timezone.utc) - timedelta(minutes=1)

    bad_token = jwt.encode(expired_data, os.getenv("SECRET_KEY"), algorithm=os.getenv("ALGORITHM", "HS256"))

    with pytest.raises(Exception):
        auth_service.decode_access_token(bad_token)

def test_llm_interface_flow():
    print("\nTest 5: Full LLM Interface Flow")
    mock_client = MockOpenAIClient()
    interface = LLMInterface(mock_client)

    user_input = "Help me save for a new phone."
    user_profile = {
        "name": "John Doe",
        "notes": "Spending too much.",
        "salary": 1200,
        "description": "John Doe needs a saving for a phone, but has lots of expenditures."
    }

    final_response = interface.get_structured_response(user_input, user_profile)

    assert isinstance(final_response, dict), "Output must be JSON dict"
    json_str = json.dumps(final_response)
    assert "John Doe" in json_str, "Deanonymizer failed to restore real name"
    assert "USER_" not in json_str, "Deanonymizer left a USER_ token in the final output"

def test_security_logger():
    print("\nTest 6: Security Logger")

    error_message = "CRITICAL ERROR: Payment failed for John Doe at john_doe@test.com"

    if not os.path.exists("logs"):
        os.makedirs("logs")
    log_path = "logs/security_audit.log"

    security_logger.error(error_message)

    with open(log_path, "r") as f:
        log_content = f.readlines()

    last_log = log_content[-1]

    assert "John Doe" not in last_log, "Real Name leaked into logs"
    assert "john_doe@test.com" not in last_log, "Real Email leaked into logs"
    assert "USER_" in last_log, "Name should be replaced with token in logs"

def test_auth_middleware():
    print("\nTest 7: API Middleware")

    response = client.post("/finance/generate-plan", json={"user_input": "test"})
    assert response.status_code == 401, "Should block request without token"

    headers = {"Authorization": "Bearer fake_token_123"}
    response = client.post("/finance/generate-plan", headers=headers, json={"user_input": "test"})
    assert response.status_code == 401, "Should block request with bad token"
