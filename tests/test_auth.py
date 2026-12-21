from httpx import AsyncClient


async def test_register_success(client: AsyncClient):
    r = await client.post("/auth/register", json={
        "first_name": "Dmitry",
        "last_name": "Ivanov",
        "nickname": "dmitry",
        "email_address": "dmitry@example.com",
        "password": "supersecret123",
    })
    assert r.status_code == 201
    data = r.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


async def test_register_duplicate_email(client: AsyncClient):
    payload = {
        "first_name": "Dmitry",
        "last_name": "Ivanov",
        "nickname": "dup1",
        "email_address": "dup@example.com",
        "password": "supersecret123",
    }
    r1 = await client.post("/auth/register", json=payload)
    assert r1.status_code == 201

    r2 = await client.post("/auth/register", json={**payload, "nickname": "dup2"})
    assert r2.status_code == 409


async def test_login_success(client: AsyncClient):
    await client.post("/auth/register", json={
        "first_name": "A", "last_name": "B", "nickname": "loginuser",
        "email_address": "login@example.com", "password": "supersecret123",
    })
    r = await client.post("/auth/login", json={
        "email_address": "login@example.com",
        "password": "supersecret123",
    })
    assert r.status_code == 200
    assert "access_token" in r.json()


async def test_login_wrong_password(client: AsyncClient):
    await client.post("/auth/register", json={
        "first_name": "A", "last_name": "B", "nickname": "wrongpass",
        "email_address": "wrong@example.com", "password": "supersecret123",
    })
    r = await client.post("/auth/login", json={
        "email_address": "wrong@example.com",
        "password": "wrongpassword",
    })
    assert r.status_code == 401