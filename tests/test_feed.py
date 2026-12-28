from httpx import AsyncClient


async def _register(client: AsyncClient, email: str, nickname: str) -> str:
    r = await client.post("/auth/register", json={
        "first_name": "T", "last_name": "U",
        "nickname": nickname, "email_address": email,
        "password": "supersecret123",
    })
    return r.json()["access_token"]


async def test_feed_shows_followed_posts(client: AsyncClient):
    token_a = await _register(client, "feed_a@example.com", "feed_a")
    token_b = await _register(client, "feed_b@example.com", "feed_b")

    # B создаёт пост
    await client.post("/posts", json={"text": "post from B"},
                      headers={"Authorization": f"Bearer {token_b}"})

    # A подписывается на B
    await client.post("/users/feed_b/follow", headers={"Authorization": f"Bearer {token_a}"})

    # Лента A должна содержать пост B
    r = await client.get("/feed", headers={"Authorization": f"Bearer {token_a}"})
    assert r.status_code == 200
    texts = [p["text"] for p in r.json()]
    assert "post from B" in texts


async def test_feed_empty_when_not_following(client: AsyncClient):
    token = await _register(client, "feed_empty@example.com", "feed_empty")
    r = await client.get("/feed", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    assert r.json() == []