import pytest


@pytest.mark.asyncio
async def test_agent_info(client):
    response = await client.get("/api/v1/agent/")
    assert response.status_code == 200
    assert response.json() == {"message": "API do agente LangGraph"}


@pytest.mark.asyncio
async def test_chat_with_agent(client):
    response = await client.post(
        "/api/v1/agent/chat",
        json={"message": "Olá, agente!", "thread_id": "thread-123"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["thread_id"] == "thread-123"
    assert "Olá, agente!" in data["reply"]

