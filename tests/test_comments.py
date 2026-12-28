from httpx import AsyncClient


async def _register(client: AsyncClient, email: str, nickname: str) -> str:
    r = await client.post("/auth/register", json={
        "first_name": "T", "last_name": "U",
        "nickname": nickname, "email_address": email,
        "password": "supersecret123",
    })
    return r.json()["access_token"]


async def test_create_and_list_comments(client: AsyncClient):
    token = await _register(client, "c1@example.com", "c1")
    created = await client.post("/posts", json={"text": "post for comments"},
                                headers={"Authorization": f"Bearer {token}"})
    post_id = created.json()["id"]

    r = await client.post(
        f"/posts/{post_id}/comments",
        json={"text": "first comment"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert r.status_code == 201
    assert r.json()["text"] == "first comment"

    l = await client.get(f"/posts/{post_id}/comments")
    assert l.status_code == 200
    assert len(l.json()) == 1
    assert l.json()[0]["text"] == "first comment"


async def test_create_comment_without_auth(client: AsyncClient):
    token = await _register(client, "c2@example.com", "c2")
    created = await client.post("/posts", json={"text": "x"},
                                headers={"Authorization": f"Bearer {token}"})
    post_id = created.json()["id"]

    r = await client.post(f"/posts/{post_id}/comments", json={"text": "no auth"})
    assert r.status_code in (401, 403)


async def test_comment_on_nonexistent_post(client: AsyncClient):
    token = await _register(client, "c3@example.com", "c3")
    r = await client.post("/posts/999999/comments", json={"text": "x"},
                          headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 404


async def test_delete_own_comment(client: AsyncClient):
    token = await _register(client, "c4@example.com", "c4")
    created = await client.post("/posts", json={"text": "x"},
                                headers={"Authorization": f"Bearer {token}"})
    post_id = created.json()["id"]
    comment = await client.post(f"/posts/{post_id}/comments", json={"text": "to delete"},
                                headers={"Authorization": f"Bearer {token}"})
    comment_id = comment.json()["id"]

    r = await client.delete(f"/comments/{comment_id}", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 204

    l = await client.get(f"/posts/{post_id}/comments")
    assert l.json() == []


async def test_delete_other_users_comment_forbidden(client: AsyncClient):
    token_a = await _register(client, "c5a@example.com", "c5a")
    token_b = await _register(client, "c5b@example.com", "c5b")

    created = await client.post("/posts", json={"text": "x"},
                                headers={"Authorization": f"Bearer {token_a}"})
    post_id = created.json()["id"]
    comment = await client.post(f"/posts/{post_id}/comments", json={"text": "mine"},
                                headers={"Authorization": f"Bearer {token_a}"})
    comment_id = comment.json()["id"]

    r = await client.delete(f"/comments/{comment_id}", headers={"Authorization": f"Bearer {token_b}"})
    assert r.status_code == 403