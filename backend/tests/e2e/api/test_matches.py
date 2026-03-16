from uuid import uuid4


def _register_user(
    client,
    *,
    email: str,
    first_name: str,
    second_name: str,
    gender: str,
    in_bank_id: str,
    android_push_token: str | None = None,
) -> dict:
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
            "android_push_token": android_push_token,
            "password": "Password123!",
        },
    )
    assert response.status_code == 201
    return response.json()


def _login(client, *, email: str, android_push_token: str | None = None) -> str:
    response = client.post(
        "/api/v1/users/auth/login",
        json={
            "email": email,
            "password": "Password123!",
            "android_push_token": android_push_token,
        },
    )
    assert response.status_code == 200
    return response.json()["access_token"]


def _auth_headers(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def _setup_incoming_like(client, *, suffix: str) -> tuple[dict, dict, str, str]:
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

    recommendations = client.get("/api/v1/recommendations", headers=_auth_headers(first_token))
    assert recommendations.status_code == 200

    first_like = client.post(
        "/api/v1/interactions/likes",
        headers=_auth_headers(first_token),
        json={"target_user_id": second_user["user"]["id"]},
    )
    assert first_like.status_code == 200

    incoming_likes = client.get("/api/v1/interactions/incoming_likes", headers=_auth_headers(second_token))
    assert incoming_likes.status_code == 200
    assert [item["liked_by_user_id"] for item in incoming_likes.json()] == [first_user["user"]["id"]]

    return first_user, second_user, first_token, second_token


def test_mutual_like_creates_match_and_creates_chat(client, mock_ml_service, mock_push_service) -> None:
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
        android_push_token="fcm-anna",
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

    response = client.patch(
        "/api/v1/users/profile",
        headers=_auth_headers(second_token),
        json={"android_push_token": "fcm-oleg"},
    )
    assert response.status_code == 200

    first_feed = client.get("/api/v1/recommendations", headers=_auth_headers(first_token))
    assert first_feed.status_code == 200

    first_like = client.post(
        "/api/v1/interactions/likes",
        headers=_auth_headers(first_token),
        json={"target_user_id": second_user["user"]["id"]},
    )
    assert first_like.status_code == 200
    assert first_like.json() == {
        "is_match": False,
        "match_id": None,
        "matched_user_id": None,
        "chat_id": None,
    }
    assert len(mock_push_service.like_calls) == 1
    assert mock_push_service.like_calls[0].recipient_user_id == second_user["user"]["id"]
    assert mock_push_service.like_calls[0].liked_by_user_id == first_user["user"]["id"]
    assert mock_push_service.match_calls == []

    incoming_likes = client.get("/api/v1/interactions/incoming_likes", headers=_auth_headers(second_token))
    assert incoming_likes.status_code == 200
    incoming_likes_payload = incoming_likes.json()
    assert incoming_likes_payload == [
        {
            "liked_by_user_id": first_user["user"]["id"],
            "first_name": "Anna",
            "second_name": first_user["user"]["second_name"],
            "age": 28,
            "city": "Moscow",
            "description": "Anna bio",
            "photo_file_keys": ["anna-photo"],
            "created_at": incoming_likes_payload[0]["created_at"],
        }
    ]

    second_like = client.post(
        "/api/v1/interactions/likes",
        headers=_auth_headers(second_token),
        json={"target_user_id": first_user["user"]["id"]},
    )
    assert second_like.status_code == 200
    assert second_like.json()["is_match"] is True
    assert second_like.json()["matched_user_id"] == first_user["user"]["id"]
    assert second_like.json()["chat_id"] is not None
    chat_id = second_like.json()["chat_id"]

    first_matches = client.get("/api/v1/interactions/matches", headers=_auth_headers(first_token))
    second_matches = client.get("/api/v1/interactions/matches", headers=_auth_headers(second_token))
    assert first_matches.status_code == 200
    assert second_matches.status_code == 200
    assert [item["first_name"] for item in first_matches.json()] == ["Oleg"]
    assert [item["first_name"] for item in second_matches.json()] == ["Anna"]

    refreshed_incoming_likes = client.get("/api/v1/interactions/incoming_likes", headers=_auth_headers(second_token))
    assert refreshed_incoming_likes.status_code == 200
    assert refreshed_incoming_likes.json() == []

    assert len(mock_push_service.match_calls) == 1
    assert mock_push_service.match_calls[0].recipient_user_id == first_user["user"]["id"]
    assert mock_push_service.match_calls[0].matched_user_id == second_user["user"]["id"]
    assert {call.chat_id for call in mock_push_service.match_calls} == {chat_id}

    first_chat = client.get(f"/api/v1/chats/{chat_id}", headers=_auth_headers(first_token))
    assert first_chat.status_code == 200
    assert first_chat.json()["status"] == "OPEN"
    assert first_chat.json()["messages"] == []


def test_like_requires_target_to_be_shown_in_feed(client, mock_ml_service) -> None:
    mock_ml_service.available = False

    suffix = uuid4().hex[:8]
    actor_email = f"anna.{suffix}@example.com"
    target_email = f"oleg.{suffix}@example.com"

    _register_user(
        client,
        email=actor_email,
        first_name="Anna",
        second_name=f"Demo-{suffix}",
        gender="FEMALE",
        in_bank_id=f"FEMALE-{suffix}",
    )
    target = _register_user(
        client,
        email=target_email,
        first_name="Oleg",
        second_name=f"Demo-{suffix}",
        gender="MALE",
        in_bank_id=f"MALE-{suffix}",
    )

    actor_token = _login(client, email=actor_email)

    response = client.post(
        "/api/v1/interactions/likes",
        headers=_auth_headers(actor_token),
        json={"target_user_id": target["user"]["id"]},
    )

    assert response.status_code == 400
    assert response.json()["message"] == "User can interact only with a profile that was already shown in the feed"


def test_like_rejects_self_interaction(client, mock_ml_service) -> None:
    mock_ml_service.available = False

    suffix = uuid4().hex[:8]
    email = f"anna.{suffix}@example.com"

    actor = _register_user(
        client,
        email=email,
        first_name="Anna",
        second_name=f"Demo-{suffix}",
        gender="FEMALE",
        in_bank_id=f"FEMALE-{suffix}",
    )
    actor_token = _login(client, email=email)

    response = client.post(
        "/api/v1/interactions/likes",
        headers=_auth_headers(actor_token),
        json={"target_user_id": actor["user"]["id"]},
    )

    assert response.status_code == 400
    assert response.json()["message"] == "User cannot interact with themselves"


def test_login_can_save_android_push_token(client, mock_ml_service, mock_push_service) -> None:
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
    _login(client, email=second_email, android_push_token="fcm-oleg")

    recommendations = client.get("/api/v1/recommendations", headers=_auth_headers(first_token))
    assert recommendations.status_code == 200

    first_like = client.post(
        "/api/v1/interactions/likes",
        headers=_auth_headers(first_token),
        json={"target_user_id": second_user["user"]["id"]},
    )

    assert first_like.status_code == 200
    assert len(mock_push_service.like_calls) == 1
    assert mock_push_service.like_calls[0].recipient_user_id == second_user["user"]["id"]
    assert mock_push_service.like_calls[0].liked_by_user_id == first_user["user"]["id"]


def test_incoming_like_disappears_after_dislike(client, mock_ml_service) -> None:
    mock_ml_service.available = False

    suffix = uuid4().hex[:8]
    first_user, second_user, _, second_token = _setup_incoming_like(client, suffix=suffix)

    response = client.post(
        "/api/v1/interactions/dislikes",
        headers=_auth_headers(second_token),
        json={"target_user_id": first_user["user"]["id"]},
    )

    assert response.status_code == 204
    incoming_likes = client.get("/api/v1/interactions/incoming_likes", headers=_auth_headers(second_token))
    assert incoming_likes.status_code == 200
    assert incoming_likes.json() == []
    _ = second_user


def test_incoming_like_disappears_after_block(client, mock_ml_service) -> None:
    mock_ml_service.available = False

    suffix = uuid4().hex[:8]
    first_user, second_user, _, second_token = _setup_incoming_like(client, suffix=suffix)

    response = client.post(
        "/api/v1/interactions/blocks",
        headers=_auth_headers(second_token),
        json={"target_user_id": first_user["user"]["id"]},
    )

    assert response.status_code == 204
    incoming_likes = client.get("/api/v1/interactions/incoming_likes", headers=_auth_headers(second_token))
    assert incoming_likes.status_code == 200
    assert incoming_likes.json() == []
    _ = second_user


def test_incoming_like_disappears_after_report(client, mock_ml_service) -> None:
    mock_ml_service.available = False

    suffix = uuid4().hex[:8]
    first_user, second_user, _, second_token = _setup_incoming_like(client, suffix=suffix)

    response = client.post(
        "/api/v1/interactions/reports",
        headers=_auth_headers(second_token),
        json={
            "target_user_id": first_user["user"]["id"],
            "reason": "SPAM",
            "comment": "not interested",
        },
    )

    assert response.status_code == 204
    incoming_likes = client.get("/api/v1/interactions/incoming_likes", headers=_auth_headers(second_token))
    assert incoming_likes.status_code == 200
    assert incoming_likes.json() == []
    _ = second_user


def test_audit_returns_like_and_match_events(client, mock_ml_service) -> None:
    mock_ml_service.available = False

    suffix = uuid4().hex[:8]
    first_email = f"anna.audit.{suffix}@example.com"
    second_email = f"oleg.audit.{suffix}@example.com"

    first_user = _register_user(
        client,
        email=first_email,
        first_name="Анна",
        second_name=f"Демо-{suffix}",
        gender="FEMALE",
        in_bank_id=f"FEMALE-AUDIT-{suffix}",
    )
    second_user = _register_user(
        client,
        email=second_email,
        first_name="Олег",
        second_name=f"Демо-{suffix}",
        gender="MALE",
        in_bank_id=f"MALE-AUDIT-{suffix}",
    )

    first_token = _login(client, email=first_email)
    second_token = _login(client, email=second_email)

    feed_response = client.get("/api/v1/recommendations", headers=_auth_headers(first_token))
    assert feed_response.status_code == 200

    first_like = client.post(
        "/api/v1/interactions/likes",
        headers=_auth_headers(first_token),
        json={"target_user_id": second_user["user"]["id"]},
    )
    assert first_like.status_code == 200

    incoming_response = client.get("/api/v1/interactions/incoming_likes", headers=_auth_headers(second_token))
    assert incoming_response.status_code == 200

    second_like = client.post(
        "/api/v1/interactions/likes",
        headers=_auth_headers(second_token),
        json={"target_user_id": first_user["user"]["id"]},
    )
    assert second_like.status_code == 200

    first_audit = client.get("/api/v1/interactions/audit", headers=_auth_headers(first_token))
    second_audit = client.get("/api/v1/interactions/audit", headers=_auth_headers(second_token))
    assert first_audit.status_code == 200
    assert second_audit.status_code == 200

    first_payload = first_audit.json()
    second_payload = second_audit.json()

    assert first_payload[0]["event_type"] == "MATCH"
    assert first_payload[0]["title"] == "Произошел мэтч"
    assert first_payload[0]["description"] == (
        f"У вас произошёл мэтч с пользователем {second_user['user']['first_name']} "
        f"{second_user['user']['second_name']}. Чат открыт."
    )

    assert second_payload[0]["event_type"] == "MATCH"
    assert second_payload[0]["title"] == "Произошел мэтч"
    assert second_payload[0]["description"] == (
        f"У вас произошёл мэтч с пользователем {first_user['user']['first_name']} "
        f"{first_user['user']['second_name']}. Чат открыт."
    )
    assert second_payload[1]["event_type"] == "LIKE_RECEIVED"
    assert second_payload[1]["title"] == "Вас лайкнули"
    assert second_payload[1]["description"] == (
        f"Пользователь {first_user['user']['first_name']} {first_user['user']['second_name']} лайкнул вас."
    )


def test_audit_returns_block_unblock_and_report_events(client, mock_ml_service) -> None:
    mock_ml_service.available = False

    suffix = uuid4().hex[:8]
    actor_email = f"anna.audit.actions.{suffix}@example.com"
    target_email = f"oleg.audit.actions.{suffix}@example.com"

    _register_user(
        client,
        email=actor_email,
        first_name="Анна",
        second_name=f"Демо-{suffix}",
        gender="FEMALE",
        in_bank_id=f"FEMALE-AUDIT-ACT-{suffix}",
    )
    target = _register_user(
        client,
        email=target_email,
        first_name="Олег",
        second_name=f"Демо-{suffix}",
        gender="MALE",
        in_bank_id=f"MALE-AUDIT-ACT-{suffix}",
    )

    actor_token = _login(client, email=actor_email)
    feed_response = client.get("/api/v1/recommendations", headers=_auth_headers(actor_token))
    assert feed_response.status_code == 200

    block_response = client.post(
        "/api/v1/interactions/blocks",
        headers=_auth_headers(actor_token),
        json={"target_user_id": target["user"]["id"]},
    )
    assert block_response.status_code == 204

    unblock_response = client.post(
        "/api/v1/interactions/unblocks",
        headers=_auth_headers(actor_token),
        json={"target_user_id": target["user"]["id"]},
    )
    assert unblock_response.status_code == 204

    report_response = client.post(
        "/api/v1/interactions/reports",
        headers=_auth_headers(actor_token),
        json={
            "target_user_id": target["user"]["id"],
            "reason": "SPAM",
            "comment": "не подходит",
        },
    )
    assert report_response.status_code == 204

    audit_response = client.get("/api/v1/interactions/audit", headers=_auth_headers(actor_token))
    assert audit_response.status_code == 200
    payload = audit_response.json()

    assert [item["event_type"] for item in payload[:3]] == ["REPORT", "UNBLOCK", "BLOCK"]
    assert [item["title"] for item in payload[:3]] == ["Жалоба", "Разблок пользователя", "Блок пользователя"]
    assert payload[0]["description"] == (
        f"Вы пожаловались на пользователя {target['user']['first_name']} {target['user']['second_name']}."
    )
    assert payload[1]["description"] == (
        f"Вы разблокировали пользователя {target['user']['first_name']} {target['user']['second_name']}."
    )
    assert payload[2]["description"] == (
        f"Вы заблокировали пользователя {target['user']['first_name']} {target['user']['second_name']}."
    )
