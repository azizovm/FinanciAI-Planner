from pydantic import BaseModel
from typing import Optional

class Token(BaseModel):
    access_token: str
    token_type: str
    user_id: int
    user_name: str

class TokenData(BaseModel):
    id: Optional[str] = None
