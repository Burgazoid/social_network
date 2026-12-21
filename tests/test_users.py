from httpx import AsyncClient


async def register_and_get_token(client: AsyncClient, email: str, nickname: str) -> str:
    r = await client.post("/auth/register", json={
        "first_name": "Test", "last_name": "User",
        "nickname": nickname, "email_address": email,
        "password": "supersecret123",
    })
    assert r.status_code == 201
    return r.json()["access_token"]


async def test_me_without_token(client: AsyncClient):
    r = await client.get("/users/me")
    assert r.status_code in (401, 403)


async def test_me_with_token(client: AsyncClient):
    token = await register_and_get_token(client, "me@example.com", "meuser")
    r = await client.get("/users/me", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    data = r.json()
    assert data["nickname"] == "meuser"
    assert "password_hash" not in data
    assert "email_address" not in data


async def test_update_me(client: AsyncClient):
    token = await register_and_get_token(client, "upd@example.com", "upduser")
    r = await client.patch(
        "/users/me",
        json={"first_name": "NewName"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert r.status_code == 200
    assert r.json()["first_name"] == "NewName"


async def test_get_public_profile(client: AsyncClient):
    await register_and_get_token(client, "pub@example.com", "pubuser")
    r = await client.get("/users/pubuser")
    assert r.status_code == 200
    assert r.json()["nickname"] == "pubuser"


async def test_get_nonexistent_user(client: AsyncClient):
    r = await client.get("/users/nonexistent_nick")
    assert r.status_code == 404