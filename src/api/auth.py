import os
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from src.auth import create_token

router = APIRouter(prefix="/auth", tags=["auth"])

ADMIN_USER = os.getenv("ADMIN_USER", "admin")
ADMIN_PASS = os.getenv("ADMIN_PASS", "admin")


class LoginIn(BaseModel):
    username: str
    password: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"


@router.post("/login", response_model=TokenOut)
def login(data: LoginIn):
    if data.username != ADMIN_USER or data.password != ADMIN_PASS:
        raise HTTPException(status_code=401, detail="Credenciais invalidas")
    return TokenOut(access_token=create_token(data.username))
