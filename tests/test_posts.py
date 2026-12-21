from httpx import AsyncClient


async def register_and_get_token(client: AsyncClient, email: str, nickname: str) -> str:
    r = await client.post("/auth/register", json={
        "first_name": "Test", "last_name": "User",
        "nickname": nickname, "email_address": email,
        "password": "supersecret123",
    })
    assert r.status_code == 201
    return r.json()["access_token"]


async def test_create_post(client: AsyncClient):
    token = await register_and_get_token(client, "p1@example.com", "p1user")
    r = await client.post(
        "/posts",
        json={"text": "hello world"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert r.status_code == 201
    data = r.json()
    assert data["text"] == "hello world"
    assert data["author_id"] > 0


async def test_create_post_unauthorized(client: AsyncClient):
    r = await client.post("/posts", json={"text": "no auth"})
    assert r.status_code in (401, 403)


async def test_list_posts(client: AsyncClient):
    r = await client.get("/posts")
    assert r.status_code == 200
    assert isinstance(r.json(), list)


async def test_list_posts_limit_validation(client: AsyncClient):
    r = await client.get("/posts?limit=500")
    assert r.status_code == 422


async def test_get_post_404(client: AsyncClient):
    r = await client.get("/posts/999999")
    assert r.status_code == 404


async def test_update_own_post(client: AsyncClient):
    token = await register_and_get_token(client, "p2@example.com", "p2user")
    created = await client.post(
        "/posts", json={"text": "old"},
        headers={"Authorization": f"Bearer {token}"},
    )
    post_id = created.json()["id"]
    r = await client.patch(
        f"/posts/{post_id}", json={"text": "new"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert r.status_code == 200
    assert r.json()["text"] == "new"


async def test_update_other_users_post_forbidden(client: AsyncClient):
    token_a = await register_and_get_token(client, "p3@example.com", "p3user")
    created = await client.post(
        "/posts", json={"text": "mine"},
        headers={"Authorization": f"Bearer {token_a}"},
    )
    post_id = created.json()["id"]

    token_b = await register_and_get_token(client, "p4@example.com", "p4user")
    r = await client.patch(
        f"/posts/{post_id}", json={"text": "hack"},
        headers={"Authorization": f"Bearer {token_b}"},
    )
    assert r.status_code == 403


async def test_delete_own_post(client: AsyncClient):
    token = await register_and_get_token(client, "p5@example.com", "p5user")
    created = await client.post(
        "/posts", json={"text": "to delete"},
        headers={"Authorization": f"Bearer {token}"},
    )
    post_id = created.json()["id"]
    r = await client.delete(
        f"/posts/{post_id}",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert r.status_code == 204

    # Проверяем, что пост действительно удалён
    r2 = await client.get(f"/posts/{post_id}")
    assert r2.status_code == 404