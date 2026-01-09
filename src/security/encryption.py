from cryptography.fernet import Fernet
import os
from dotenv import load_dotenv

load_dotenv()

class EncryptionService:
    def __init__(self):
        key = os.getenv("ENCRYPTION_KEY")
        if not key:
            raise ValueError("ENCRYPTION_KEY is missing")

        self.key = key.encode()
        self.cipher = Fernet(self.key)

    def encrypt_data(self, data: str) -> str:
        if not data:
            raise ValueError("Empty data")

        data_string = str(data)
        encrypted_bytes = self.cipher.encrypt(data_string.encode())
        return encrypted_bytes.decode()

    def decrypt_data(self, encrypted_token: str) -> str:
        if not encrypted_token:
            raise ValueError("Empty data")
        try:
            decrypted_bytes = self.cipher.decrypt(encrypted_token.encode())
            return decrypted_bytes.decode()
        except Exception as e:
            print(f"Decryption failed: {e}")
            return None

encryption_service = EncryptionService()