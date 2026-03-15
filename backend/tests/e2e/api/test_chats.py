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


def test_chat_lifecycle(client, mock_ml_service, mock_push_service) -> None:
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
        "/api/v1/interactions/likes",
        headers=_auth_headers(first_token),
        json={"target_user_id": second_user["user"]["id"]},
    )
    second_like = client.post(
        "/api/v1/interactions/likes",
        headers=_auth_headers(second_token),
        json={"target_user_id": first_user["user"]["id"]},
    )
    assert second_like.status_code == 200
    chat_id = second_like.json()["chat_id"]
    assert chat_id is not None

    list_response = client.get("/api/v1/chats", headers=_auth_headers(first_token))
    assert list_response.status_code == 200
    assert list_response.json()[0]["counterpart"]["user_id"] == second_user["user"]["id"]

    send_response = client.post(
        f"/api/v1/chats/{chat_id}/messages",
        headers=_auth_headers(first_token),
        json={"text": "message-1"},
    )
    assert send_response.status_code == 201
    assert len(mock_push_service.message_received_calls) == 1
    assert mock_push_service.message_received_calls[0].recipient_user_id == second_user["user"]["id"]
    assert mock_push_service.message_received_calls[0].sender_user_id == first_user["user"]["id"]
    assert mock_push_service.message_received_calls[0].chat_id == chat_id
    assert mock_push_service.message_received_calls[0].text == "message-1"

    chat_response = client.get(f"/api/v1/chats/{chat_id}", headers=_auth_headers(second_token))
    assert chat_response.status_code == 200
    assert chat_response.json()["status"] == "OPEN"
    assert chat_response.json()["messages"] == [
        {
            "message_id": chat_response.json()["messages"][0]["message_id"],
            "sender_user_id": first_user["user"]["id"],
            "created_at": chat_response.json()["messages"][0]["created_at"],
            "text": "message-1",
        }
    ]

    block_response = client.post(
        "/api/v1/interactions/blocks",
        headers=_auth_headers(second_token),
        json={"target_user_id": first_user["user"]["id"]},
    )
    assert block_response.status_code == 204

    blocked_chat = client.get(f"/api/v1/chats/{chat_id}", headers=_auth_headers(first_token))
    assert blocked_chat.status_code == 200
    assert blocked_chat.json()["status"] == "BLOCKED"

    blocked_send = client.post(
        f"/api/v1/chats/{chat_id}/messages",
        headers=_auth_headers(first_token),
        json={"text": "message-2"},
    )
    assert blocked_send.status_code == 400

    delete_response = client.delete(f"/api/v1/chats/{chat_id}", headers=_auth_headers(first_token))
    assert delete_response.status_code == 204

    missing_chat = client.get(f"/api/v1/chats/{chat_id}", headers=_auth_headers(first_token))
    assert missing_chat.status_code == 404


def test_non_participant_cannot_access_or_modify_foreign_chat(client, mock_ml_service) -> None:
    mock_ml_service.available = False

    suffix = uuid4().hex[:8]
    first_email = f"anna.{suffix}@example.com"
    second_email = f"oleg.{suffix}@example.com"
    third_email = f"ivan.{suffix}@example.com"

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
    _register_user(
        client,
        email=third_email,
        first_name="Ivan",
        second_name=f"Demo-{suffix}",
        gender="MALE",
        in_bank_id=f"THIRD-{suffix}",
    )

    first_token = _login(client, email=first_email)
    second_token = _login(client, email=second_email)
    third_token = _login(client, email=third_email)

    client.get("/api/v1/recommendations", headers=_auth_headers(first_token))
    client.get("/api/v1/recommendations", headers=_auth_headers(second_token))

    client.post(
        "/api/v1/interactions/likes",
        headers=_auth_headers(first_token),
        json={"target_user_id": second_user["user"]["id"]},
    )
    second_like = client.post(
        "/api/v1/interactions/likes",
        headers=_auth_headers(second_token),
        json={"target_user_id": first_user["user"]["id"]},
    )
    chat_id = second_like.json()["chat_id"]

    get_response = client.get(f"/api/v1/chats/{chat_id}", headers=_auth_headers(third_token))
    assert get_response.status_code == 403

    send_response = client.post(
        f"/api/v1/chats/{chat_id}/messages",
        headers=_auth_headers(third_token),
        json={"text": "intrusion"},
    )
    assert send_response.status_code == 403

    delete_response = client.delete(f"/api/v1/chats/{chat_id}", headers=_auth_headers(third_token))
    assert delete_response.status_code == 403


def test_cannot_send_message_to_deleted_chat(client, mock_ml_service) -> None:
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
        "/api/v1/interactions/likes",
        headers=_auth_headers(first_token),
        json={"target_user_id": second_user["user"]["id"]},
    )
    second_like = client.post(
        "/api/v1/interactions/likes",
        headers=_auth_headers(second_token),
        json={"target_user_id": first_user["user"]["id"]},
    )
    chat_id = second_like.json()["chat_id"]

    delete_response = client.delete(f"/api/v1/chats/{chat_id}", headers=_auth_headers(first_token))
    assert delete_response.status_code == 204

    send_response = client.post(
        f"/api/v1/chats/{chat_id}/messages",
        headers=_auth_headers(second_token),
        json={"text": "message-after-delete"},
    )
    assert send_response.status_code == 404
