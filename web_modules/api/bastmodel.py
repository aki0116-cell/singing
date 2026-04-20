from pydantic import BaseModel, EmailStr
from typing import Optional

class GoogleLoginRequest(BaseModel):
    externalId: str
    email: EmailStr
    displayName: Optional[str] = None