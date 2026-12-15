from datetime import datetime, timedelta, timezone
from enum import IntEnum
from typing import Callable, Literal

import jwt  # type: ignore[import-not-found]  # PyJWT is an external runtime dependency
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel

from app.core.config import settings

RoleLiteral = Literal["employee", "manager", "admin"]


class RoleLevel(IntEnum):
    employee = 1
    manager = 2
    admin = 3


class CurrentUser(BaseModel):
    user_id: str
    role: RoleLiteral


# auto_error=False ensures missing Authorization headers return 401 (not FastAPI's default 403)
bearer_scheme = HTTPBearer(auto_error=False)


def create_access_token(
    user_id: str,
    role: RoleLiteral,
    expires_delta: timedelta | None = None,
) -> str:
    now = datetime.now(timezone.utc)
    expire = now + (
        expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )

    payload = {
        "sub": user_id,
        "role": role,
        "iat": now,
        "exp": expire,
    }
    return jwt.encode(
        payload,
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM,
    )


def get_current_user(
    request: Request,
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> CurrentUser:
    auth_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    if credentials is None or credentials.scheme.lower() != "bearer":
        raise auth_exception

    try:
        payload = jwt.decode(
            credentials.credentials,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM],
            options={"require": ["exp", "sub", "role"]},
        )
        user_id: str | None = payload.get("sub")
        role: str | None = payload.get("role")

        if not user_id or role not in RoleLevel.__members__:
            raise auth_exception

        user = CurrentUser(user_id=user_id, role=role)  # type: ignore[arg-type]

    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except jwt.PyJWTError:
        raise auth_exception

    # Attach to request.state so RequestLoggingMiddleware includes them automatically
    request.state.user_id = user.user_id
    request.state.role = user.role

    return user


def require_role(min_role: RoleLiteral) -> Callable[[CurrentUser], CurrentUser]:
    required_level = RoleLevel[min_role]

    def _role_checker(
        current_user: CurrentUser = Depends(get_current_user),
    ) -> CurrentUser:
        if RoleLevel[current_user.role] < required_level:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Insufficient permissions. Required role: {min_role}",
            )
        return current_user

    return _role_checker
