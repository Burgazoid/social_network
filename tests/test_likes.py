from httpx import AsyncClient


async def _register(client: AsyncClient, email: str, nickname: str) -> str:
    r = await client.post("/auth/register", json={
        "first_name": "T", "last_name": "U",
        "nickname": nickname, "email_address": email,
        "password": "supersecret123",
    })
    return r.json()["access_token"]


async def test_like_and_unlike(client: AsyncClient):
    token = await _register(client, "like1@example.com", "like1")
    created = await client.post("/posts", json={"text": "like me"},
                                headers={"Authorization": f"Bearer {token}"})
    post_id = created.json()["id"]

    r = await client.post(f"/posts/{post_id}/like", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 201
    assert r.json()["likes_count"] == 1

    r2 = await client.post(f"/posts/{post_id}/like", headers={"Authorization": f"Bearer {token}"})
    assert r2.status_code == 409

    p = await client.get(f"/posts/{post_id}")
    assert p.json()["likes_count"] == 1

    r3 = await client.delete(f"/posts/{post_id}/like", headers={"Authorization": f"Bearer {token}"})
    assert r3.status_code == 204

    p2 = await client.get(f"/posts/{post_id}")
    assert p2.json()["likes_count"] == 0


async def test_like_nonexistent_post(client: AsyncClient):
    token = await _register(client, "like2@example.com", "like2")
    r = await client.post("/posts/999999/like", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 404


async def test_unlike_not_liked(client: AsyncClient):
    token = await _register(client, "like3@example.com", "like3")
    created = await client.post("/posts", json={"text": "x"},
                                headers={"Authorization": f"Bearer {token}"})
    post_id = created.json()["id"]
    r = await client.delete(f"/posts/{post_id}/like", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 404