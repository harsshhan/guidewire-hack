"""Auth schemas."""

from pydantic import BaseModel
from typing import Optional


class OTPVerifyRequest(BaseModel):
    firebase_token: str
    phone: str


class OTPVerifyResponse(BaseModel):
    access_token: str
    worker_id: Optional[int] = None
    is_new_user: bool
    message: str
