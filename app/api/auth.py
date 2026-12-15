from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from app.core.config import settings
from app.core.security import (
    CurrentUser,
    RoleLiteral,
    create_access_token,
    get_current_user,
    require_role,
)

router = APIRouter(tags=["auth"])


class TokenRequest(BaseModel):
    user_id: str = Field(..., min_length=1)
    role: RoleLiteral


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int


@router.post("/auth/token", response_model=TokenResponse)
def issue_token(body: TokenRequest) -> TokenResponse:
    token = create_access_token(user_id=body.user_id, role=body.role)
    return TokenResponse(
        access_token=token,
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )


@router.get("/whoami", response_model=CurrentUser)
def whoami(current_user: CurrentUser = Depends(get_current_user)) -> CurrentUser:
    return current_user


@router.get("/admin/ping")
def admin_ping(current_user: CurrentUser = Depends(require_role("admin"))) -> dict:
    return {
        "status": "ok",
        "message": "pong",
        "verified_admin": current_user.user_id,
    }
