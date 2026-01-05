import sys
import os
import pytest
from datetime import timedelta, datetime, timezone
from security.encryption import encryption_service
from security.anonymizer import anonymizer_service
from security.auth import auth_service
from services.llm_interface import llm_service
from jose import jwt
from src.security.monitoring import security_logger

sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

def test_security_basics():
    print("STARTING SECURITY LAYER TEST\n")
    print("TEST 1: ANONYMIZER")

    raw_goal_data = {
        "user_id": 1,
        "title": "Surgery Fund for Mary Stone",
        "description": "Save for Mom's surgery. Call Dr. Bob at 555-0199 in New York.",  # Should be MASKED
        "category": "health",
        "target_amount": 5000.0,
        "notes": "Email details to mom@test.com",
        "created_at": "2025-12-22",
        "updated_at": "2025-12-25",
        "completed_at": "2025-12-28"
    }

    print(f"Input Data: {raw_goal_data}")

    clean_data = anonymizer_service.anonymize_user_profile(raw_goal_data)

    if "user_id" in clean_data:
        print("Failed to delete user id")
    elif "[EMAIL ANONYMIZED]" not in clean_data.get("notes",""):
        print("Failed to anonymize email")
    elif "[PHONE ANONYMIZED]" not in clean_data.get("description",""):
        print("Failed to anonymize phone number")

    elif "Mary Stone" in clean_data.get("title", ""):
        print("Failed: Real name 'Mary Stone' is still visible in title!")

    # 2. Ensure Token is PRESENT
    elif "USER_" not in clean_data.get("title", ""):
        print("Failed: Name was masked, but not with a 'USER_...' token.")
    else:
        print(f"{clean_data}")
        print("Success: Unnecessary infos deleted. Also PII is anonymized")

    print("\nTEST 2: Data Encryption")
    sensitive_info = "MySecretBankAccountNumber"

    try:
        cipher_text = encryption_service.encrypt_data(sensitive_info)
        print(f"Encrypted: {cipher_text[:15]}...")

        plain_text = encryption_service.decrypt_data(cipher_text)

        if plain_text == sensitive_info:
            print(f"SUCCESS: Decrypted data matches original.")
        else:
            print(f"FAILED: Data mismatch!")

    except Exception as e:
        print(f"{str(e)}")

    print("\nTEST 3: Authentication Flow")

    user_password = "securePassword123"
    hashed = auth_service.get_password_hash(user_password)
    is_valid = auth_service.verify_password(user_password, hashed)

    if is_valid:
        print("Password Hashing: Verified successfully.")
    else:
        print("Password Hashing Failed.")

    user_data = {"sub": "test_user_id"}
    token = auth_service.create_access_token(user_data)
    print(f"Token Generated: {token[:15]}...")

    try:
        decoded = auth_service.decode_token(token)
        if decoded["sub"] == "test_user_id":
            print("Token Decode: Verified successfully.")
    except ValueError as e:
        print(f"Token Decode Failed: {e}")

    print("Testing Expired Token")

    expired_payload = user_data.copy()
    expired_payload["exp"] = datetime.now(timezone.utc) - timedelta(days=1)
    bad_token = jwt.encode(expired_payload, os.getenv("SECRET_KEY"), algorithm="HS256")

    try:
        auth_service.decode_token(bad_token)
        print("FAILED: Setup accepted an expired token!")
    except ValueError:
        print("SUCCESS: Expired token was strictly rejected.")

@pytest.mark.asyncio
async def test_financial_advice_pipeline():
    input_text = "My name is Alice and I earn 5000 dollars."
    print(f"\n🧪 Testing with input: {input_text}")
    final_response = await llm_service.get_financial_advice(input_text)
    print(f"✅ Final Result: {final_response}")
    assert isinstance(final_response, str)
    assert len(final_response) > 0
    assert "Alice" in final_response, "Failed: The real name 'Alice' was not restored in the final response!"


def test_log_monitoring():
    print("\n--- TEST 5: LOG MONITORING ---")

    secret_message = "CRITICAL ERROR: Payment failed for Mary Stone at mary@test.com"
    print(f"👀 Attempting to log: '{secret_message}'")

    security_logger.error(secret_message)
    log_path = "logs/security_audit.log"
    with open(log_path, "r") as f:
        log_content = f.read()

    last_log = log_content.strip().split("\n")[-1]
    print(f"📄 Written to file:   '{last_log}'")

    assert "Mary Stone" not in last_log, "❌ FAILED: Real name leaked into logs!"
    assert "USER_" in last_log, "✅ Name was successfully masked in logs."
    assert "[EMAIL" in last_log or "@" not in last_log.split()[-1], "✅ Email was masked."

    print("✅ Log Monitoring Success: PII was scrubbed before hitting the disk.")