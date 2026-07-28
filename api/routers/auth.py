from typing import Any
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from api.deps import get_db, get_current_user
from db.models.user import User
from core.security import verify_password, get_password_hash, create_access_token
from api.schemas.auth import UserCreate, UserResponse, LoginRequest, TokenSchema

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register New User Account"
)
async def register(
    user_in: UserCreate,
    db: AsyncSession = Depends(get_db)
) -> Any:
    """
    Registers a new user account with hashed password and role assignment.
    """
    result = await db.execute(select(User).where(User.email == user_in.email))
    existing_user = result.scalar_one_or_none()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A user with this email address already exists."
        )

    new_user = User(
        email=user_in.email,
        hashed_password=get_password_hash(user_in.password),
        full_name=user_in.full_name,
        role=user_in.role.value,
        is_active=True
    )
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    return new_user


@router.post(
    "/login",
    response_model=TokenSchema,
    summary="Authenticate User & Issue Access Token"
)
async def login(
    login_req: LoginRequest,
    db: AsyncSession = Depends(get_db)
) -> Any:
    """
    Authenticates user credentials and generates a signed JWT token.
    """
    result = await db.execute(select(User).where(User.email == login_req.email))
    user = result.scalar_one_or_none()

    if not user or not verify_password(login_req.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email address or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User account is inactive."
        )

    access_token = create_access_token(
        subject=user.id,
        role=user.role,
        email=user.email
    )

    return TokenSchema(
        access_token=access_token,
        token_type="bearer",
        user=UserResponse.model_validate(user)
    )


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Get Current Authenticated User Profile"
)
async def get_me(
    current_user: User = Depends(get_current_user)
) -> Any:
    """
    Returns profile information for the currently authenticated bearer token user.
    """
    return current_user
