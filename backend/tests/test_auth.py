from datetime import timedelta

import pytest
from app.core.config import get_settings
from app.core.security import create_access_token, decode_access_token


@pytest.mark.asyncio
async def test_login_success(client):
    settings = get_settings()
    response = await client.post("/api/v1/auth/login", data={"username": settings.DEFAULT_USER_EMAIL, "password": settings.DEFAULT_USER_PASSWORD})
    assert response.status_code == 200
    data = response.json()
    assert data["token_type"] == "bearer"
    assert decode_access_token(data["access_token"])["sub"] == settings.DEFAULT_USER_EMAIL


@pytest.mark.asyncio
@pytest.mark.parametrize("username,password", [("wrong@example.com", "bad"), ("admin@example.com", "bad")])
async def test_login_invalid_credentials(client, username, password):
    response = await client.post("/api/v1/auth/login", data={"username": username, "password": password})
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_chat_requires_auth(client):
    response = await client.post("/api/v1/agent/chat", json={"message": "hello"})
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_chat_rejects_invalid_or_expired_token(client):
    for token in ("not-a-token", create_access_token("admin@example.com", timedelta(seconds=-1))):
        response = await client.post("/api/v1/agent/chat", json={"message": "hello"}, headers={"Authorization": f"Bearer {token}"})
        assert response.status_code == 401
