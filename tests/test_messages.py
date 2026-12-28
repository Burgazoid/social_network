from httpx import AsyncClient


async def _register(client: AsyncClient, email: str, nickname: str) -> str:
    r = await client.post("/auth/register", json={
        "first_name": "T", "last_name": "U",
        "nickname": nickname, "email_address": email,
        "password": "supersecret123",
    })
    return r.json()["access_token"]


async def test_send_and_get_dialog(client: AsyncClient):
    token_a = await _register(client, "m_a@example.com", "m_a")
    token_b = await _register(client, "m_b@example.com", "m_b")

    r = await client.post("/messages", json={
        "recipient_nickname": "m_b", "text": "hello B",
    }, headers={"Authorization": f"Bearer {token_a}"})
    assert r.status_code == 201
    assert r.json()["text"] == "hello B"

    r2 = await client.post("/messages", json={
        "recipient_nickname": "m_a", "text": "hi A",
    }, headers={"Authorization": f"Bearer {token_b}"})
    assert r2.status_code == 201

    d = await client.get("/messages/m_b", headers={"Authorization": f"Bearer {token_a}"})
    assert d.status_code == 200
    texts = [m["text"] for m in d.json()]
    assert "hello B" in texts and "hi A" in texts


async def test_send_to_self_forbidden(client: AsyncClient):
    token = await _register(client, "m_self@example.com", "m_self")
    r = await client.post("/messages", json={
        "recipient_nickname": "m_self", "text": "me",
    }, headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 400


async def test_send_to_nonexistent(client: AsyncClient):
    token = await _register(client, "m_ne@example.com", "m_ne")
    r = await client.post("/messages", json={
        "recipient_nickname": "ghost", "text": "x",
    }, headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 404


async def test_dialog_requires_auth(client: AsyncClient):
    r = await client.get("/messages/someone")
    assert r.status_code in (401, 403)