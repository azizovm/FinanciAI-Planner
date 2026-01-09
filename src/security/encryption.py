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
        try:
            self.cipher = Fernet(self.key)
        except ValueError:
            raise ValueError("Invalid key: ENCRYPTION_KEY must be generated using Fernet.generate_key() to be compatible")

    def encrypt_data(self, data: str) -> str:
        if not data:
            raise ValueError("Empty data")

        data_string = str(data)
        return self.cipher.encrypt(data_string.encode()).decode()

    def decrypt_data(self, encrypted_token: str) -> str:
        if not encrypted_token:
            raise ValueError("Empty data")

        return self.cipher.decrypt(encrypted_token.encode()).decode()

encryption_service = EncryptionService()