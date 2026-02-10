from datetime import timedelta
from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.security import OAuth2PasswordRequestForm

import jwt
from jwt.exceptions import InvalidTokenError

from app.api.deps import CurrentUser, SessionDep, get_current_active_superuser
from app.core import security
from app.core.config import settings
from app.core.exceptions import AppHTTPException
from app.core.rate_limit import login_rate_limiter
from app.models.base import Message
from app.modules.auth.schemas import NewPassword, Token, TokenPayload
from app.modules.auth.service import authenticate
from app.modules.users.models import User
from app.modules.users.schemas import UserPublic, UserUpdate
from app.modules.users.service import get_user_by_email, update_user
from app.services.audit import AuditService
from app.utils import (
    generate_password_reset_token,
    generate_reset_password_email,
    send_email,
    verify_password_reset_token,
)

router = APIRouter(tags=["login"])


@router.post("/login/access-token")
def login_access_token(
    session: SessionDep,
    request: Request,
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
) -> Token:
    """
    OAuth2 compatible token login, get an access token for future requests
    """
    email = form_data.username
    ip_address = request.client.host if request.client else None

    if login_rate_limiter.is_rate_limited(email):
        AuditService.log(
            session,
            action="user.login.rate_limited",
            resource_type="user",
            details={"email": email},
            ip_address=ip_address,
        )
        raise AppHTTPException(
            status_code=429,
            detail="Too many login attempts, try again later",
            code="RATE_LIMITED",
        )

    user = authenticate(session=session, email=email, password=form_data.password)
    if not user:
        login_rate_limiter.record_failed_attempt(email)
        AuditService.log(
            session,
            action="user.login.failed",
            resource_type="user",
            details={"email": email, "reason": "invalid_credentials"},
            ip_address=ip_address,
        )
        raise HTTPException(status_code=400, detail="Incorrect email or password")
    elif not user.is_active:
        AuditService.log(
            session,
            action="user.login.failed",
            user_id=user.id,
            resource_type="user",
            resource_id=user.id,
            details={"email": email, "reason": "inactive_user"},
            ip_address=ip_address,
        )
        raise HTTPException(status_code=400, detail="Inactive user")

    login_rate_limiter.reset(email)

    AuditService.log(
        session,
        action="user.login.success",
        user_id=user.id,
        resource_type="user",
        resource_id=user.id,
        details={"email": email},
        ip_address=ip_address,
    )

    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    tenant_id_str = str(user.tenant_id)
    return Token(
        access_token=security.create_access_token(
            user.id, expires_delta=access_token_expires, tenant_id=tenant_id_str
        ),
        refresh_token=security.create_refresh_token(user.id, tenant_id=tenant_id_str),
    )


@router.post("/login/refresh-token")
def refresh_access_token(session: SessionDep, body: dict) -> Token:
    """
    Get a new access token using a refresh token
    """
    refresh_token = body.get("refresh_token")
    if not refresh_token:
        raise HTTPException(status_code=400, detail="Refresh token required")
    try:
        payload = jwt.decode(
            refresh_token, settings.SECRET_KEY, algorithms=[security.ALGORITHM]
        )
        token_data = TokenPayload(**payload)
    except InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid refresh token")
    if token_data.type != "refresh":
        raise HTTPException(status_code=401, detail="Invalid token type")
    user = session.get(User, token_data.sub)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if not user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    tenant_id_str = str(user.tenant_id)
    return Token(
        access_token=security.create_access_token(
            user.id, expires_delta=access_token_expires, tenant_id=tenant_id_str
        ),
        refresh_token=security.create_refresh_token(user.id, tenant_id=tenant_id_str),
    )


@router.post("/login/test-token", response_model=UserPublic)
def test_token(current_user: CurrentUser) -> Any:
    """
    Test access token
    """
    return current_user


@router.post("/logout")
def logout(session: SessionDep, request: Request, current_user: CurrentUser) -> Message:
    """
    Logout current user (server-side audit only, client clears tokens)
    """
    ip_address = request.client.host if request.client else None
    AuditService.log(
        session,
        action="user.logout",
        user_id=current_user.id,
        resource_type="user",
        resource_id=current_user.id,
        details={"email": current_user.email},
        ip_address=ip_address,
    )
    return Message(message="Logged out successfully")


@router.post("/password-recovery/{email}")
def recover_password(email: str, session: SessionDep) -> Message:
    """
    Password Recovery
    """
    user = get_user_by_email(session=session, email=email)

    if user:
        password_reset_token = generate_password_reset_token(email=email)
        email_data = generate_reset_password_email(
            email_to=user.email, email=email, token=password_reset_token
        )
        send_email(
            email_to=user.email,
            subject=email_data.subject,
            html_content=email_data.html_content,
        )
    return Message(
        message="If that email is registered, we sent a password recovery link"
    )


@router.post("/reset-password/")
def reset_password(session: SessionDep, body: NewPassword) -> Message:
    """
    Reset password
    """
    email = verify_password_reset_token(token=body.token)
    if not email:
        raise HTTPException(status_code=400, detail="Invalid token")
    user = get_user_by_email(session=session, email=email)
    if not user:
        raise HTTPException(status_code=400, detail="Invalid token")
    elif not user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")
    user_in_update = UserUpdate(password=body.new_password)
    update_user(session=session, db_user=user, user_in=user_in_update)
    return Message(message="Password updated successfully")


@router.post(
    "/password-recovery-html-content/{email}",
    dependencies=[Depends(get_current_active_superuser)],
    response_class=HTMLResponse,
)
def recover_password_html_content(email: str, session: SessionDep) -> Any:
    """
    HTML Content for Password Recovery
    """
    user = get_user_by_email(session=session, email=email)

    if not user:
        raise HTTPException(
            status_code=404,
            detail="The user with this username does not exist in the system.",
        )
    password_reset_token = generate_password_reset_token(email=email)
    email_data = generate_reset_password_email(
        email_to=user.email, email=email, token=password_reset_token
    )

    return HTMLResponse(
        content=email_data.html_content, headers={"subject:": email_data.subject}
    )
