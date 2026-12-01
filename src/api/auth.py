from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from src.auth import create_token
from config.settings import get_settings

router = APIRouter(prefix="/auth", tags=["auth"])

settings = get_settings()
ADMIN_USER = settings.admin_user
ADMIN_PASS = settings.admin_pass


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
