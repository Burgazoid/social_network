from httpx import AsyncClient


async def _register(client: AsyncClient, email: str, nickname: str) -> str:
    r = await client.post("/auth/register", json={
        "first_name": "T", "last_name": "U",
        "nickname": nickname, "email_address": email,
        "password": "supersecret123",
    })
    assert r.status_code == 201
    return r.json()["access_token"]


async def test_follow_and_unfollow(client: AsyncClient):
    token_a = await _register(client, "fa@example.com", "fa")
    token_b = await _register(client, "fb@example.com", "fb")

    # A подписывается на B
    r = await client.post("/users/fb/follow", headers={"Authorization": f"Bearer {token_a}"})
    assert r.status_code == 201

    # Повторная подписка — 409
    r2 = await client.post("/users/fb/follow", headers={"Authorization": f"Bearer {token_a}"})
    assert r2.status_code == 409

    # Отписка
    r3 = await client.delete("/users/fb/follow", headers={"Authorization": f"Bearer {token_a}"})
    assert r3.status_code == 204


async def test_follow_self_forbidden(client: AsyncClient):
    token = await _register(client, "self@example.com", "selfuser")
    r = await client.post("/users/selfuser/follow", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 400


async def test_follow_nonexistent_user(client: AsyncClient):
    token = await _register(client, "nf@example.com", "nfuser")
    r = await client.post("/users/ghost/follow", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 404


async def test_followers_and_stats(client: AsyncClient):
    token_a = await _register(client, "sta@example.com", "sta")
    token_b = await _register(client, "stb@example.com", "stb")
    await client.post("/users/stb/follow", headers={"Authorization": f"Bearer {token_a}"})

    r = await client.get("/users/stb/followers")
    assert r.status_code == 200
    assert any(u["nickname"] == "sta" for u in r.json())

    s = await client.get("/users/stb/stats")
    assert s.status_code == 200
    assert s.json()["followers_count"] == 1
    assert s.json()["following_count"] == 0