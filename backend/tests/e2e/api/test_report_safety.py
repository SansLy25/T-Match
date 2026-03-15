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


def _ban_user_with_reports(client, *, banned_user_id: str) -> None:
    suffix = uuid4().hex[:8]
    for index in range(5):
        reporter_email = f"reporter.{index}.{suffix}@example.com"
        _register_user(
            client,
            email=reporter_email,
            first_name=f"Reporter{index}",
            second_name=f"Demo-{suffix}",
            gender="FEMALE",
            in_bank_id=f"REPORTER-{suffix}-{index}",
        )
        reporter_token = _login(client, email=reporter_email)

        feed_response = client.get("/api/v1/recommendations", headers=_auth_headers(reporter_token))
        assert feed_response.status_code == 200
        assert any(candidate["user_id"] == banned_user_id for candidate in feed_response.json()["candidates"])

        report_response = client.post(
            "/api/v1/interactions/reports",
            headers=_auth_headers(reporter_token),
            json={
                "target_user_id": banned_user_id,
                "reason": "SPAM",
                "comment": f"report {index}",
            },
        )
        assert report_response.status_code == 204


def test_banned_user_cannot_record_actions(client, mock_ml_service) -> None:
    mock_ml_service.available = False

    suffix = uuid4().hex[:8]
    banned_email = f"banned.{suffix}@example.com"
    target_email = f"target.{suffix}@example.com"

    banned_user = _register_user(
        client,
        email=banned_email,
        first_name="Banned",
        second_name=f"Demo-{suffix}",
        gender="MALE",
        in_bank_id=f"BANNED-{suffix}",
    )
    target_user = _register_user(
        client,
        email=target_email,
        first_name="Target",
        second_name=f"Demo-{suffix}",
        gender="FEMALE",
        in_bank_id=f"TARGET-{suffix}",
    )

    banned_token = _login(client, email=banned_email)

    initial_feed_response = client.get("/api/v1/recommendations", headers=_auth_headers(banned_token))
    assert initial_feed_response.status_code == 200
    assert any(candidate["user_id"] == target_user["user"]["id"] for candidate in initial_feed_response.json()["candidates"])

    _ban_user_with_reports(
        client,
        banned_user_id=banned_user["user"]["id"],
    )

    action_response = client.post(
        "/api/v1/interactions/actions",
        headers=_auth_headers(banned_token),
        json={
            "target_user_id": target_user["user"]["id"],
            "action": "LIKE",
        },
    )

    assert action_response.status_code == 403
    assert action_response.json()["code"] == "forbidden"


def test_banned_user_cannot_get_feed(client, mock_ml_service) -> None:
    mock_ml_service.available = False

    suffix = uuid4().hex[:8]
    banned_email = f"feed.banned.{suffix}@example.com"
    target_email = f"feed.target.{suffix}@example.com"

    banned_user = _register_user(
        client,
        email=banned_email,
        first_name="Banned",
        second_name=f"Demo-{suffix}",
        gender="MALE",
        in_bank_id=f"BANNED-FEED-{suffix}",
    )
    _register_user(
        client,
        email=target_email,
        first_name="Target",
        second_name=f"Demo-{suffix}",
        gender="FEMALE",
        in_bank_id=f"TARGET-FEED-{suffix}",
    )

    _ban_user_with_reports(
        client,
        banned_user_id=banned_user["user"]["id"],
    )
    banned_token = _login(client, email=banned_email)

    feed_response = client.get("/api/v1/recommendations", headers=_auth_headers(banned_token))

    assert feed_response.status_code == 403
    assert feed_response.json()["code"] == "forbidden"
