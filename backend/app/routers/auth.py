import hashlib
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.config import settings
from app.core.security import create_access_token, create_refresh_token, hash_password, verify_password
from app.dependencies import get_current_user
from app.models import ClientProfile, RefreshToken, SurveyorProfile, User
from app.schemas import LoginRequest, PasswordChangeRequest, RefreshRequest, RegisterRequest, TokenResponse, UserResponse

router = APIRouter(prefix="/api/v1/auth", tags=["Authentication"])


def issue_refresh_token(db: Session, user: User) -> str:
    raw = create_refresh_token()
    digest = hashlib.sha256(raw.encode()).hexdigest()
    token = RefreshToken(user_id=user.id, token_hash=digest, expires_at=datetime.now(timezone.utc) + timedelta(days=settings.refresh_token_days))
    db.add(token)
    return raw


def authenticate_user(db: Session, email: str, password: str) -> User:
    user = db.scalar(select(User).where(User.email == email.lower()))
    if not user or not verify_password(password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    if user.account_status != "ACTIVE":
        raise HTTPException(status_code=403, detail="Account is inactive")
    return user


def create_token_response(db: Session, user: User) -> TokenResponse:
    refresh = issue_refresh_token(db, user)
    db.commit()
    return TokenResponse(access_token=create_access_token(str(user.id), user.role), refresh_token=refresh)


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED, summary="Register a client or surveyor")
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    existing = db.scalar(select(User).where(User.email == payload.email.lower()))
    if existing:
        raise HTTPException(status_code=409, detail="A user with this email already exists")
    user = User(email=payload.email.lower(), full_name=payload.full_name, phone=payload.phone, password_hash=hash_password(payload.password), role=payload.role)
    db.add(user)
    db.flush()
    if payload.role == "SURVEYOR":
        db.add(SurveyorProfile(user_id=user.id))
    else:
        db.add(ClientProfile(user_id=user.id))
    db.commit()
    db.refresh(user)
    return user


@router.post("/login", response_model=TokenResponse, summary="Login and receive tokens")
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = authenticate_user(db, payload.email, payload.password)
    return create_token_response(db, user)


@router.post("/refresh", response_model=TokenResponse, summary="Refresh an access token")
def refresh(payload: RefreshRequest, db: Session = Depends(get_db)):
    digest = hashlib.sha256(payload.refresh_token.encode()).hexdigest()
    now = datetime.now(timezone.utc)
    token = db.scalar(select(RefreshToken).where(RefreshToken.token_hash == digest, RefreshToken.revoked == False))
    expires = token.expires_at if token else None
    if expires and expires.tzinfo is None:
        expires = expires.replace(tzinfo=timezone.utc)
    if not token or expires <= now:
        raise HTTPException(status_code=401, detail="Invalid or expired refresh token")
    token.revoked = True
    db.flush()
    refresh = issue_refresh_token(db, token.user)
    db.commit()
    return TokenResponse(access_token=create_access_token(str(token.user.id), token.user.role), refresh_token=refresh)


@router.post("/logout", response_model=dict, summary="Revoke the supplied refresh token")
def logout(payload: RefreshRequest, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    digest = hashlib.sha256(payload.refresh_token.encode()).hexdigest()
    token = db.scalar(select(RefreshToken).where(RefreshToken.token_hash == digest, RefreshToken.user_id == user.id))
    if token:
        token.revoked = True
        db.commit()
    return {"message": "Refresh token revoked"}


@router.get("/me", response_model=UserResponse, summary="Get current authenticated user")
def me(user: User = Depends(get_current_user)):
    return user


@router.post("/password/change", response_model=dict, summary="Change current password")
def change_password(payload: PasswordChangeRequest, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if not verify_password(payload.current_password, user.password_hash):
        raise HTTPException(status_code=400, detail="Current password is incorrect")
    user.password_hash = hash_password(payload.new_password)
    db.query(RefreshToken).filter(RefreshToken.user_id == user.id).update({"revoked": True})
    db.commit()
    return {"message": "Password changed successfully"}
