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


def _ban_user_with_reports(
    client,
    *,
    target_user_id: str,
    reporter_gender: str,
    reporter_prefix: str,
    suffix: str,
) -> None:
    for index in range(5):
        reporter_email = f"{reporter_prefix}.{index}.{suffix}@example.com"
        reporter = _register_user(
            client,
            email=reporter_email,
            first_name=f"Reporter{index}",
            second_name=f"Demo-{suffix}",
            gender=reporter_gender,
            in_bank_id=f"{reporter_prefix.upper()}-{index}-{suffix}",
        )
        reporter_token = _login(client, email=reporter_email)
        recommendations = client.get("/api/v1/recommendations", headers=_auth_headers(reporter_token))
        assert recommendations.status_code == 200
        assert any(candidate["user_id"] == target_user_id for candidate in recommendations.json()["candidates"])

        report_response = client.post(
            "/api/v1/interactions/reports",
            headers=_auth_headers(reporter_token),
            json={
                "target_user_id": target_user_id,
                "reason": "SPAM",
                "comment": f"report-{index}",
            },
        )
        assert report_response.status_code == 204
        _ = reporter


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

    unblock_response = client.post(
        "/api/v1/interactions/unblocks",
        headers=_auth_headers(second_token),
        json={"target_user_id": first_user["user"]["id"]},
    )
    assert unblock_response.status_code == 204

    reopened_chat = client.get(f"/api/v1/chats/{chat_id}", headers=_auth_headers(first_token))
    assert reopened_chat.status_code == 200
    assert reopened_chat.json()["status"] == "OPEN"

    reopened_send = client.post(
        f"/api/v1/chats/{chat_id}/messages",
        headers=_auth_headers(first_token),
        json={"text": "message-2"},
    )
    assert reopened_send.status_code == 201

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


def test_banned_user_can_only_read_chat_but_cannot_interact(client, mock_ml_service) -> None:
    mock_ml_service.available = False

    suffix = uuid4().hex[:8]
    banned_email = f"oleg.{suffix}@example.com"
    first_female_email = f"anna.{suffix}@example.com"
    second_female_email = f"maria.{suffix}@example.com"

    banned_user = _register_user(
        client,
        email=banned_email,
        first_name="Oleg",
        second_name=f"Demo-{suffix}",
        gender="MALE",
        in_bank_id=f"MALE-{suffix}",
    )
    first_female = _register_user(
        client,
        email=first_female_email,
        first_name="Anna",
        second_name=f"Demo-{suffix}",
        gender="FEMALE",
        in_bank_id=f"FEMALE-1-{suffix}",
    )
    second_female = _register_user(
        client,
        email=second_female_email,
        first_name="Maria",
        second_name=f"Demo-{suffix}",
        gender="FEMALE",
        in_bank_id=f"FEMALE-2-{suffix}",
    )

    banned_token = _login(client, email=banned_email)
    first_female_token = _login(client, email=first_female_email)

    banned_feed = client.get("/api/v1/recommendations", headers=_auth_headers(banned_token))
    assert banned_feed.status_code == 200
    seen_ids = {candidate["user_id"] for candidate in banned_feed.json()["candidates"]}
    assert first_female["user"]["id"] in seen_ids
    assert second_female["user"]["id"] in seen_ids

    first_female_feed = client.get("/api/v1/recommendations", headers=_auth_headers(first_female_token))
    assert first_female_feed.status_code == 200

    first_like = client.post(
        "/api/v1/interactions/likes",
        headers=_auth_headers(banned_token),
        json={"target_user_id": first_female["user"]["id"]},
    )
    assert first_like.status_code == 200

    second_like = client.post(
        "/api/v1/interactions/likes",
        headers=_auth_headers(first_female_token),
        json={"target_user_id": banned_user["user"]["id"]},
    )
    assert second_like.status_code == 200
    chat_id = second_like.json()["chat_id"]
    assert chat_id is not None

    _ban_user_with_reports(
        client,
        target_user_id=banned_user["user"]["id"],
        reporter_gender="FEMALE",
        reporter_prefix="reporter",
        suffix=suffix,
    )

    chats_response = client.get("/api/v1/chats", headers=_auth_headers(banned_token))
    assert chats_response.status_code == 200
    assert chats_response.json()[0]["chat_id"] == chat_id

    chat_response = client.get(f"/api/v1/chats/{chat_id}", headers=_auth_headers(banned_token))
    assert chat_response.status_code == 200
    assert chat_response.json()["chat_id"] == chat_id

    send_response = client.post(
        f"/api/v1/chats/{chat_id}/messages",
        headers=_auth_headers(banned_token),
        json={"text": "blocked-message"},
    )
    assert send_response.status_code == 403

    delete_response = client.delete(f"/api/v1/chats/{chat_id}", headers=_auth_headers(banned_token))
    assert delete_response.status_code == 403

    like_response = client.post(
        "/api/v1/interactions/likes",
        headers=_auth_headers(banned_token),
        json={"target_user_id": second_female["user"]["id"]},
    )
    assert like_response.status_code == 403

    dislike_response = client.post(
        "/api/v1/interactions/dislikes",
        headers=_auth_headers(banned_token),
        json={"target_user_id": second_female["user"]["id"]},
    )
    assert dislike_response.status_code == 403

    block_response = client.post(
        "/api/v1/interactions/blocks",
        headers=_auth_headers(banned_token),
        json={"target_user_id": second_female["user"]["id"]},
    )
    assert block_response.status_code == 403

    report_response = client.post(
        "/api/v1/interactions/reports",
        headers=_auth_headers(banned_token),
        json={"target_user_id": second_female["user"]["id"], "reason": "SPAM", "comment": "blocked"},
    )
    assert report_response.status_code == 403
