from uuid import uuid4


def _register_user(client, *, email: str, first_name: str, second_name: str, gender: str, in_bank_id: str) -> dict:
    response = client.post(
        "/api/v1/users/auth/register",
        json={
            "first_name": first_name,
            "second_name": second_name,
            "gender": gender,
            "age": 28,
            "city": "Moscow",
            "email": email,
            "in_bank_id": in_bank_id,
            "public_key": f"pk-{first_name.lower()}",
            "description": f"{first_name} bio",
            "photo_file_keys": [f"{first_name.lower()}-photo"],
            "password": "Password123!",
        },
    )
    assert response.status_code == 201
    return response.json()


def _login(client, *, email: str) -> str:
    response = client.post(
        "/api/v1/users/auth/login",
        json={"email": email, "password": "Password123!"},
    )
    assert response.status_code == 200
    return response.json()["access_token"]


def _auth_headers(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def test_chat_lifecycle(client, mock_ml_service) -> None:
    mock_ml_service.available = False

    suffix = uuid4().hex[:8]
    first_email = f"anna.{suffix}@example.com"
    second_email = f"oleg.{suffix}@example.com"

    first_user = _register_user(
        client,
        email=first_email,
        first_name="Anna",
        second_name=f"Demo-{suffix}",
        gender="FEMALE",
        in_bank_id=f"FEMALE-{suffix}",
    )
    second_user = _register_user(
        client,
        email=second_email,
        first_name="Oleg",
        second_name=f"Demo-{suffix}",
        gender="MALE",
        in_bank_id=f"MALE-{suffix}",
    )

    first_token = _login(client, email=first_email)
    second_token = _login(client, email=second_email)

    client.get("/api/v1/recommendations", headers=_auth_headers(first_token))
    client.get("/api/v1/recommendations", headers=_auth_headers(second_token))

    client.post(
        "/api/v1/interactions/actions",
        headers=_auth_headers(first_token),
        json={"target_user_id": second_user["user"]["id"], "action": "LIKE"},
    )
    second_like = client.post(
        "/api/v1/interactions/actions",
        headers=_auth_headers(second_token),
        json={"target_user_id": first_user["user"]["id"], "action": "LIKE"},
    )
    assert second_like.status_code == 200
    chat_id = second_like.json()["chat_id"]
    assert chat_id is not None

    list_response = client.get("/api/v1/chats", headers=_auth_headers(first_token))
    assert list_response.status_code == 200
    assert list_response.json()[0]["counterpart"]["user_id"] == second_user["user"]["id"]
    assert list_response.json()[0]["counterpart"]["public_key"] == "pk-oleg"

    send_response = client.post(
        f"/api/v1/chats/{chat_id}/messages",
        headers=_auth_headers(first_token),
        json={"cipher_text": "encrypted-message-1"},
    )
    assert send_response.status_code == 201

    chat_response = client.get(f"/api/v1/chats/{chat_id}", headers=_auth_headers(second_token))
    assert chat_response.status_code == 200
    assert chat_response.json()["status"] == "OPEN"
    assert chat_response.json()["counterpart"]["public_key"] == "pk-anna"
    assert chat_response.json()["messages"] == [
        {
            "message_id": chat_response.json()["messages"][0]["message_id"],
            "sender_user_id": first_user["user"]["id"],
            "created_at": chat_response.json()["messages"][0]["created_at"],
            "cipher_text": "encrypted-message-1",
        }
    ]

    block_response = client.post(
        "/api/v1/interactions/actions",
        headers=_auth_headers(second_token),
        json={"target_user_id": first_user["user"]["id"], "action": "BLOCK"},
    )
    assert block_response.status_code == 200
    assert block_response.json()["is_match"] is False

    blocked_chat = client.get(f"/api/v1/chats/{chat_id}", headers=_auth_headers(first_token))
    assert blocked_chat.status_code == 200
    assert blocked_chat.json()["status"] == "BLOCKED"

    blocked_send = client.post(
        f"/api/v1/chats/{chat_id}/messages",
        headers=_auth_headers(first_token),
        json={"cipher_text": "encrypted-message-2"},
    )
    assert blocked_send.status_code == 400

    delete_response = client.delete(f"/api/v1/chats/{chat_id}", headers=_auth_headers(first_token))
    assert delete_response.status_code == 204

    missing_chat = client.get(f"/api/v1/chats/{chat_id}", headers=_auth_headers(first_token))
    assert missing_chat.status_code == 404
