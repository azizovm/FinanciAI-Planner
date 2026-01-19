from datetime import datetime, timedelta, timezone
from typing import Dict
from jose import jwt, JWTError
from passlib.context import CryptContext
import os
from dotenv import load_dotenv

load_dotenv()
SECRET_KEY = os.getenv("SECRET_KEY")
if not SECRET_KEY:
    # Demo/dev fallback so login works without extra env setup.
    # For production you MUST set SECRET_KEY to a strong random value.
    SECRET_KEY = "dev-secret-key-change-me"
ALGORITHM = "HS256"
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class AuthService:
    def get_password_hash(self, pwd: str) -> str:
        return pwd_context.hash(pwd)

    def verify_password(self, original_pwd: str, hashed_pwd: str) -> bool:
        return pwd_context.verify(original_pwd, hashed_pwd)

    def create_access_token(self, data: Dict[str, any]) -> str:
        if not SECRET_KEY:
            raise ValueError("There is no SECRET_KEY")

        data_to_encode = data.copy()
        expiration_time = datetime.now(timezone.utc) + timedelta(minutes=30)
        data_to_encode.update({"exp": expiration_time})
        encoded_jwt = jwt.encode(data_to_encode, SECRET_KEY, algorithm=ALGORITHM)
        return encoded_jwt

    def decode_access_token(self, token: str) -> Dict[str, any]:
        try:
            return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        except JWTError:
            raise ValueError("Invalid or Expired Token")

auth_service = AuthService()