from uuid import uuid4

from src.application.interfaces.ml_service import MLRecommendation

MALE_IN_BANK_ID = "4b7922bbac8d164280ca0649bf858fdb1f50d2522a334780507c1be8f7fc6d37"
FEMALE_IN_BANK_ID = "1be3e6e36b2d171e89efd10e8b26c4380a046fcb789f5e516d4da6d3f9434ff9"
SECOND_FEMALE_IN_BANK_ID = "6e651d849a4a63c794ec5a242dbc3ccee7f16504234646adb0f65320c3335f49"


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


def test_register_login_profile_and_recommendations_e2e(client, mock_ml_service) -> None:
    suffix = uuid4().hex[:8]
    male_email = f"roman.{suffix}@example.com"
    female_email = f"anna.{suffix}@example.com"
    second_female_email = f"maria.{suffix}@example.com"

    _register_user(
        client,
        email=male_email,
        first_name="Roman",
        second_name=f"Demo-{suffix}",
        gender="MALE",
        in_bank_id=MALE_IN_BANK_ID,
    )
    _register_user(
        client,
        email=female_email,
        first_name="Anna",
        second_name=f"Demo-{suffix}",
        gender="FEMALE",
        in_bank_id=FEMALE_IN_BANK_ID,
    )
    _register_user(
        client,
        email=second_female_email,
        first_name="Maria",
        second_name=f"Demo-{suffix}",
        gender="FEMALE",
        in_bank_id=SECOND_FEMALE_IN_BANK_ID,
    )

    assert [call.user.in_bank_id for call in mock_ml_service.register_calls] == [
        MALE_IN_BANK_ID,
        FEMALE_IN_BANK_ID,
        SECOND_FEMALE_IN_BANK_ID,
    ]
    assert all(call.transactions for call in mock_ml_service.register_calls)

    mock_ml_service.recommendations_by_user[MALE_IN_BANK_ID] = [
        MLRecommendation(
            in_bank_id=FEMALE_IN_BANK_ID,
            explanation_preview=["shared cafes", "same tempo"],
            candidate_user_tags=["кофе", "прогулки"],
        ),
        MLRecommendation(
            in_bank_id=SECOND_FEMALE_IN_BANK_ID,
            explanation_preview=["likes travel"],
            candidate_user_tags=["путешествия"],
        ),
    ]

    token = _login(client, email=male_email)

    profile_response = client.get("/api/v1/users/profile", headers=_auth_headers(token))
    assert profile_response.status_code == 200
    assert profile_response.json()["email"] == male_email

    recommendations_response = client.get("/api/v1/recommendations", headers=_auth_headers(token))
    assert recommendations_response.status_code == 200
    response_payload = recommendations_response.json()
    assert response_payload == {
        "candidates": [
            {
                "user_id": response_payload["candidates"][0]["user_id"],
                "first_name": "Anna",
                "second_name": response_payload["candidates"][0]["second_name"],
                "age": 28,
                "city": "Moscow",
                "description": "Anna bio",
                "photo_file_keys": ["anna-photo"],
                "tags": ["кофе", "прогулки"],
                "explanation": ["shared cafes", "same tempo"],
            },
            {
                "user_id": response_payload["candidates"][1]["user_id"],
                "first_name": "Maria",
                "second_name": response_payload["candidates"][1]["second_name"],
                "age": 28,
                "city": "Moscow",
                "description": "Maria bio",
                "photo_file_keys": ["maria-photo"],
                "tags": ["путешествия"],
                "explanation": ["likes travel"],
            },
        ],
        "ml_used": True,
    }

    second_recommendations_response = client.get("/api/v1/recommendations", headers=_auth_headers(token))
    assert second_recommendations_response.status_code == 200
    assert second_recommendations_response.json() == {"candidates": [], "ml_used": True}


def test_recommendations_filter_same_gender_even_when_ml_returns_them(client, mock_ml_service) -> None:
    suffix = uuid4().hex[:8]
    current_female_email = f"current.female.{suffix}@example.com"
    male_email = f"oleg.{suffix}@example.com"
    other_female_email = f"other.female.{suffix}@example.com"

    _register_user(
        client,
        email=current_female_email,
        first_name="Irina",
        second_name=f"Demo-{suffix}",
        gender="FEMALE",
        in_bank_id=FEMALE_IN_BANK_ID,
    )
    _register_user(
        client,
        email=male_email,
        first_name="Oleg",
        second_name=f"Demo-{suffix}",
        gender="MALE",
        in_bank_id=MALE_IN_BANK_ID,
    )
    _register_user(
        client,
        email=other_female_email,
        first_name="Kate",
        second_name=f"Demo-{suffix}",
        gender="FEMALE",
        in_bank_id=SECOND_FEMALE_IN_BANK_ID,
    )

    mock_ml_service.recommendations_by_user[FEMALE_IN_BANK_ID] = [
        MLRecommendation(
            in_bank_id=SECOND_FEMALE_IN_BANK_ID,
            explanation_preview=["same gender should be filtered"],
            candidate_user_tags=["ignored"],
        ),
        MLRecommendation(
            in_bank_id=MALE_IN_BANK_ID,
            explanation_preview=["valid match"],
            candidate_user_tags=["спорт", "книги"],
        ),
    ]

    token = _login(client, email=current_female_email)

    response = client.get("/api/v1/recommendations", headers=_auth_headers(token))
    assert response.status_code == 200
    response_payload = response.json()
    assert response_payload == {
        "candidates": [
            {
                "user_id": response_payload["candidates"][0]["user_id"],
                "first_name": "Oleg",
                "second_name": response_payload["candidates"][0]["second_name"],
                "age": 28,
                "city": "Moscow",
                "description": "Oleg bio",
                "photo_file_keys": ["oleg-photo"],
                "tags": ["спорт", "книги"],
                "explanation": ["valid match"],
            }
        ],
        "ml_used": True,
    }


def test_recommendations_fallback_returns_only_opposite_gender_when_ml_is_unavailable(client, mock_ml_service) -> None:
    suffix = uuid4().hex[:8]
    current_email = f"current.{suffix}@example.com"
    first_other_email = f"first.{suffix}@example.com"
    second_other_email = f"second.{suffix}@example.com"

    _register_user(
        client,
        email=current_email,
        first_name="Roman",
        second_name=f"Demo-{suffix}",
        gender="MALE",
        in_bank_id=MALE_IN_BANK_ID,
    )
    _register_user(
        client,
        email=first_other_email,
        first_name="Anna",
        second_name=f"Demo-{suffix}",
        gender="FEMALE",
        in_bank_id=FEMALE_IN_BANK_ID,
    )
    _register_user(
        client,
        email=second_other_email,
        first_name="Oleg",
        second_name=f"Demo-{suffix}",
        gender="MALE",
        in_bank_id=SECOND_FEMALE_IN_BANK_ID,
    )

    mock_ml_service.available = False
    token = _login(client, email=current_email)

    response = client.get("/api/v1/recommendations", headers=_auth_headers(token))
    assert response.status_code == 200
    response_payload = response.json()

    assert response_payload["ml_used"] is False
    assert [candidate["first_name"] for candidate in response_payload["candidates"]] == ["Anna"]
    assert all(candidate["tags"] == [] for candidate in response_payload["candidates"])
    assert all(candidate["explanation"] == [] for candidate in response_payload["candidates"])
