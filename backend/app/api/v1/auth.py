from datetime import datetime, timezone, timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from app.core.database import get_db
from app.core.security import (
    verify_password,
    get_password_hash,
    create_access_token,
    create_refresh_token,
    decode_token
)
from app.models.user import User, UserSession
from app.models.settings import UserSettings
from app.schemas.auth import (
    UserCreate,
    UserLogin,
    UserResponse,
    Token,
    PasswordChange,
    PasswordResetRequest,
    PasswordResetConfirm
)
from app.api.deps import get_current_user
from app.services.audit_service import AuditService

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user_in: UserCreate, db: AsyncSession = Depends(get_db)):
    # Check if user already exists
    existing = await db.execute(select(User).where(User.email == user_in.email.lower()))
    if existing.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User with this email already exists."
        )
    
    user = User(
        email=user_in.email.lower(),
        hashed_password=get_password_hash(user_in.password),
        full_name=user_in.full_name
    )
    db.add(user)
    await db.flush()

    # Initialize default settings for user
    settings = UserSettings(user_id=user.id)
    db.add(settings)
    await db.commit()
    await db.refresh(user)

    await AuditService.log_event(
        db, action="USER_REGISTRATION", user_id=user.id, details={"email": user.email}
    )

    return user

@router.post("/login", response_model=Token)
async def login(credentials: UserLogin, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.email == credentials.email.lower()))
    user = result.scalar_one_or_none()

    if not user or not verify_password(credentials.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not user.is_active:
        raise HTTPException(status_code=400, detail="Account is disabled")

    access_token = create_access_token(user.id)
    refresh_token = create_refresh_token(user.id)

    # Store refresh session
    session = UserSession(
        user_id=user.id,
        refresh_token=refresh_token,
        expires_at=datetime.now(timezone.utc) + timedelta(days=7)
    )
    db.add(session)
    await db.commit()

    await AuditService.log_event(
        db, action="USER_LOGIN", user_id=user.id, details={"email": user.email}
    )

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }

@router.post("/refresh", response_model=Token)
async def refresh_token(token_data: dict, db: AsyncSession = Depends(get_db)):
    raw_refresh = token_data.get("refresh_token")
    if not raw_refresh:
        raise HTTPException(status_code=400, detail="Refresh token required")
    
    payload = decode_token(raw_refresh)
    if not payload or payload.get("type") != "refresh":
        raise HTTPException(status_code=401, detail="Invalid refresh token")
    
    user_id = payload.get("sub")
    # Verify session in DB
    result = await db.execute(
        select(UserSession).where(
            UserSession.user_id == user_id,
            UserSession.refresh_token == raw_refresh
        )
    )
    session = result.scalar_one_or_none()
    if not session or session.expires_at.replace(tzinfo=timezone.utc) < datetime.now(timezone.utc):
        raise HTTPException(status_code=401, detail="Session expired or invalidated")

    new_access = create_access_token(user_id)
    new_refresh = create_refresh_token(user_id)

    # Rotate refresh token
    session.refresh_token = new_refresh
    session.expires_at = datetime.now(timezone.utc) + timedelta(days=7)
    await db.commit()

    return {
        "access_token": new_access,
        "refresh_token": new_refresh,
        "token_type": "bearer"
    }

@router.post("/logout")
async def logout(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    await db.execute(delete(UserSession).where(UserSession.user_id == current_user.id))
    await db.commit()
    await AuditService.log_event(db, action="USER_LOGOUT", user_id=current_user.id)
    return {"message": "Logged out successfully"}

@router.get("/me", response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_user)):
    return current_user

@router.post("/change-password")
async def change_password(
    data: PasswordChange,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    if not verify_password(data.current_password, current_user.hashed_password):
        raise HTTPException(status_code=400, detail="Current password incorrect")
    
    current_user.hashed_password = get_password_hash(data.new_password)
    await db.commit()
    await AuditService.log_event(db, action="PASSWORD_CHANGE", user_id=current_user.id)
    return {"message": "Password updated successfully"}

@router.post("/forgot-password")
async def forgot_password(data: PasswordResetRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.email == data.email.lower()))
    user = result.scalar_one_or_none()
    if not user:
        # Don't expose whether the user exists or not for security
        return {"message": "If the email is registered, a password reset authorization token has been generated."}
    
    # Generate password reset token valid for 1 hour
    reset_token = create_access_token(user.id, expires_delta=timedelta(hours=1))
    await AuditService.log_event(db, action="PASSWORD_RESET_REQUEST", user_id=user.id)
    return {
        "message": "Password reset authorization token generated successfully.",
        "reset_token": reset_token
    }

@router.post("/reset-password")
async def reset_password(data: PasswordResetConfirm, db: AsyncSession = Depends(get_db)):
    payload = decode_token(data.token)
    if not payload:
        raise HTTPException(status_code=400, detail="Invalid or expired reset token")
    
    user_id = payload.get("sub")
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="User account not found")
    
    user.hashed_password = get_password_hash(data.new_password)
    # Invalidate existing user sessions
    await db.execute(delete(UserSession).where(UserSession.user_id == user.id))
    await db.commit()

    await AuditService.log_event(db, action="PASSWORD_RESET_COMPLETED", user_id=user.id)
    return {"message": "Password has been successfully reset. Please sign in with your new password."}
