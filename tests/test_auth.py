import pytest
from httpx import AsyncClient
from core.security import verify_password, get_password_hash, create_access_token, decode_access_token


def test_password_hashing():
    """
    Test password hashing and verification methods.
    """
    password = "MySuperSecretPassword123!"
    hashed = get_password_hash(password)
    assert hashed != password
    assert verify_password(password, hashed) is True
    assert verify_password("WrongPassword", hashed) is False


def test_jwt_token_encode_decode():
    """
    Test JWT access token creation and decoding.
    """
    token = create_access_token(
        subject="user-123",
        role="ADMIN",
        email="admin@fleet-ai.com"
    )
    payload = decode_access_token(token)
    assert payload is not None
    assert payload["sub"] == "user-123"
    assert payload["role"] == "ADMIN"
    assert payload["email"] == "admin@fleet-ai.com"


@pytest.mark.asyncio
async def test_user_registration_and_login_flow(async_client: AsyncClient):
    """
    Test user registration, login, token retrieval, and /auth/me profile fetching.
    """
    email = "new_dispatcher@fleet-ai.com"
    password = "SecurePassword123!"

    # 1. Register
    reg_response = await async_client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": password,
            "full_name": "Test Dispatcher User",
            "role": "DISPATCHER"
        }
    )
    assert reg_response.status_code == 201
    user_data = reg_response.json()
    assert user_data["email"] == email
    assert user_data["role"] == "DISPATCHER"

    # 2. Login
    login_response = await async_client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password}
    )
    assert login_response.status_code == 200
    token_data = login_response.json()
    assert "access_token" in token_data
    token = token_data["access_token"]

    # 3. Access Protected /auth/me endpoint
    me_response = await async_client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert me_response.status_code == 200
    profile = me_response.json()
    assert profile["email"] == email
    assert profile["role"] == "DISPATCHER"


@pytest.mark.asyncio
async def test_unauthorized_access(async_client: AsyncClient):
    """
    Test accessing protected endpoint without token returns 401.
    """
    response = await async_client.get("/api/v1/auth/me")
    assert response.status_code == 401
