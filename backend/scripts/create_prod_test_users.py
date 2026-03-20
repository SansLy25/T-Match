from __future__ import annotations

import argparse
import csv
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib import error, request

BASE_DIR = Path(__file__).resolve().parents[1]
SEED_DATA_PATH = BASE_DIR / "src" / "infrastructure" / "bootstrap" / "demo_users_data.json"
TRANSACTIONS_PATH = BASE_DIR / "transaction.csv"
DEFAULT_BASE_URL = "https://team-25-backend-machine-bdf8bd.pages.prodcontest.ru"
DEFAULT_PASSWORD = "Password123!"
DEFAULT_TIMEOUT_SECONDS = 30


@dataclass(frozen=True)
class TemplateUser:
    first_name: str
    second_name: str
    gender: str
    age: int
    city: str
    description: str
    photo_file_keys: list[str]


@dataclass(frozen=True)
class CreatedUser:
    email: str
    password: str
    user_id: str
    access_token: str
    gender: str


class ApiError(RuntimeError):
    pass


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Create deterministic test users via production API.",
    )
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL)
    parser.add_argument("--password", default=DEFAULT_PASSWORD)
    parser.add_argument("--demo-password", default=DEFAULT_PASSWORD)
    parser.add_argument("--ready-count", type=int, default=30)
    parser.add_argument("--onboarding-count", type=int, default=30)
    parser.add_argument("--timeout-seconds", type=int, default=DEFAULT_TIMEOUT_SECONDS)
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Prepare payloads and print a summary without calling the API.",
    )
    return parser.parse_args()


def load_seed_payload() -> dict[str, Any]:
    with SEED_DATA_PATH.open(encoding="utf-8") as file:
        return json.load(file)


def load_available_in_bank_ids(*, excluded_ids: set[str], required_count: int) -> list[str]:
    available_ids: list[str] = []
    seen_ids: set[str] = set()

    with TRANSACTIONS_PATH.open(encoding="utf-8") as file:
        for row in csv.DictReader(file):
            in_bank_id = row["party_rk"]
            if in_bank_id in excluded_ids or in_bank_id in seen_ids:
                continue
            seen_ids.add(in_bank_id)
            available_ids.append(in_bank_id)
            if len(available_ids) >= required_count:
                return available_ids

    msg = f"Not enough free in_bank_id values in {TRANSACTIONS_PATH}. Need {required_count}, got {len(available_ids)}."
    raise ValueError(msg)


def build_templates(seed_payload: dict[str, Any], *, count: int, offset: int) -> list[TemplateUser]:
    avatars_by_id = {avatar["id"]: avatar["key"] for avatar in seed_payload["avatars"]}
    seed_users = seed_payload["users"][offset : offset + count]

    return [
        TemplateUser(
            first_name=item["first_name"],
            second_name=item["second_name"],
            gender=item["gender"],
            age=item["age"],
            city=item["city"],
            description=item["description"],
            photo_file_keys=[avatars_by_id[avatar_id] for avatar_id in item["avatar_ids"]],
        )
        for item in seed_users
    ]


def build_user_payloads(
    *,
    templates: list[TemplateUser],
    emails_prefix: str,
    password: str,
    in_bank_ids: list[str],
    with_photos: bool,
    description_override: str | None | object = ...,
) -> list[dict[str, Any]]:
    payloads: list[dict[str, Any]] = []

    for index, (template, in_bank_id) in enumerate(zip(templates, in_bank_ids, strict=True), start=1):
        payloads.append(
            {
                "first_name": template.first_name,
                "second_name": template.second_name,
                "gender": template.gender,
                "age": template.age,
                "city": template.city,
                "email": f"{emails_prefix}{index:02d}@example.com",
                "in_bank_id": in_bank_id,
                "photo_file_keys": template.photo_file_keys if with_photos else [],
                "password": password,
            }
        )
        if description_override is ...:
            payloads[-1]["description"] = template.description
        else:
            payloads[-1]["description"] = description_override

    return payloads


def request_json(
    *,
    method: str,
    url: str,
    expected_statuses: set[int],
    timeout_seconds: int,
    headers: dict[str, str] | None = None,
    json_body: dict[str, Any] | None = None,
) -> tuple[int, Any]:
    request_headers = dict(headers or {})
    body: bytes | None = None
    if json_body is not None:
        body = json.dumps(json_body, ensure_ascii=False).encode("utf-8")
        request_headers["Content-Type"] = "application/json"

    req = request.Request(
        url=url,
        data=body,
        headers=request_headers,
        method=method,
    )

    try:
        with request.urlopen(req, timeout=timeout_seconds) as response:
            payload = response.read().decode("utf-8")
            status = response.status
            content_type = response.headers.get("Content-Type", "")
    except error.HTTPError as exc:
        payload = exc.read().decode("utf-8", errors="replace")
        status = exc.code
        content_type = exc.headers.get("Content-Type", "")
        if status not in expected_statuses:
            msg = f"{method} {url} failed with status {status}: {payload}"
            raise ApiError(msg) from exc
    except error.URLError as exc:
        msg = f"{method} {url} failed: {exc.reason}"
        raise ApiError(msg) from exc

    if status not in expected_statuses:
        msg = f"{method} {url} failed with status {status}: {payload}"
        raise ApiError(msg)

    if "application/json" in content_type:
        return status, json.loads(payload)
    return status, payload


def login_user(
    *,
    base_url: str,
    email: str,
    password: str,
    timeout_seconds: int,
) -> str:
    _, payload = request_json(
        method="POST",
        url=f"{base_url}/api/v1/users/auth/login",
        expected_statuses={200},
        timeout_seconds=timeout_seconds,
        json_body={"email": email, "password": password},
    )
    return payload["access_token"]


def get_current_user_id(
    *,
    base_url: str,
    access_token: str,
    timeout_seconds: int,
) -> str:
    _, payload = request_json(
        method="GET",
        url=f"{base_url}/api/v1/users/profile",
        expected_statuses={200},
        timeout_seconds=timeout_seconds,
        headers={"Authorization": f"Bearer {access_token}"},
    )
    return payload["id"]


def register_or_login_user(
    *,
    base_url: str,
    payload: dict[str, Any],
    timeout_seconds: int,
) -> CreatedUser:
    status, response = request_json(
        method="POST",
        url=f"{base_url}/api/v1/users/auth/register",
        expected_statuses={201, 409},
        timeout_seconds=timeout_seconds,
        json_body=payload,
    )

    if status == 201:
        return CreatedUser(
            email=payload["email"],
            password=payload["password"],
            user_id=response["user"]["id"],
            access_token=response["tokens"]["access_token"],
            gender=payload["gender"],
        )

    access_token = login_user(
        base_url=base_url,
        email=payload["email"],
        password=payload["password"],
        timeout_seconds=timeout_seconds,
    )
    user_id = get_current_user_id(
        base_url=base_url,
        access_token=access_token,
        timeout_seconds=timeout_seconds,
    )
    return CreatedUser(
        email=payload["email"],
        password=payload["password"],
        user_id=user_id,
        access_token=access_token,
        gender=payload["gender"],
    )


def send_like(
    *,
    base_url: str,
    access_token: str,
    target_user_id: str,
    timeout_seconds: int,
) -> None:
    request_json(
        method="POST",
        url=f"{base_url}/api/v1/interactions/likes",
        expected_statuses={200},
        timeout_seconds=timeout_seconds,
        headers={"Authorization": f"Bearer {access_token}"},
        json_body={"target_user_id": target_user_id},
    )


def pick_demo_liker_emails(seed_payload: dict[str, Any]) -> dict[str, list[str]]:
    male_emails: list[str] = []
    female_emails: list[str] = []

    for item in seed_payload["users"]:
        if item["gender"] == "MALE" and len(male_emails) < 6:
            male_emails.append(item["email"])
        if item["gender"] == "FEMALE" and len(female_emails) < 6:
            female_emails.append(item["email"])
        if len(male_emails) >= 6 and len(female_emails) >= 6:
            break

    if len(male_emails) < 2 or len(female_emails) < 2:
        msg = "Not enough demo users to perform likes."
        raise ValueError(msg)

    return {"MALE": male_emails, "FEMALE": female_emails}


def ensure_demo_liker_tokens(
    *,
    base_url: str,
    demo_password: str,
    liker_emails_by_gender: dict[str, list[str]],
    timeout_seconds: int,
) -> dict[str, str]:
    emails = sorted({email for emails in liker_emails_by_gender.values() for email in emails})
    tokens: dict[str, str] = {}

    for email in emails:
        tokens[email] = login_user(
            base_url=base_url,
            email=email,
            password=demo_password,
            timeout_seconds=timeout_seconds,
        )

    return tokens


def build_like_plan(
    *,
    users: list[CreatedUser],
    liker_emails_by_gender: dict[str, list[str]],
) -> list[tuple[str, str]]:
    plan: list[tuple[str, str]] = []
    opposite_gender_by_target = {"MALE": "FEMALE", "FEMALE": "MALE"}

    for index, user in enumerate(users):
        liker_gender = opposite_gender_by_target[user.gender]
        candidates = liker_emails_by_gender[liker_gender]
        first_liker = candidates[index % len(candidates)]
        second_liker = candidates[(index + 1) % len(candidates)]
        plan.append((first_liker, user.user_id))
        plan.append((second_liker, user.user_id))

    return plan


def main() -> None:
    args = parse_args()
    seed_payload = load_seed_payload()
    total_count = args.ready_count + args.onboarding_count
    excluded_ids = {user["in_bank_id"] for user in seed_payload["users"]}
    free_in_bank_ids = load_available_in_bank_ids(
        excluded_ids=excluded_ids,
        required_count=total_count,
    )

    ready_templates = build_templates(seed_payload, count=args.ready_count, offset=0)
    onboarding_templates = build_templates(
        seed_payload,
        count=args.onboarding_count,
        offset=args.ready_count,
    )

    ready_payloads = build_user_payloads(
        templates=ready_templates,
        emails_prefix="test_ready",
        password=args.password,
        in_bank_ids=free_in_bank_ids[: args.ready_count],
        with_photos=True,
    )
    onboarding_payloads = build_user_payloads(
        templates=onboarding_templates,
        emails_prefix="on_boarding",
        password=args.password,
        in_bank_ids=free_in_bank_ids[args.ready_count :],
        with_photos=False,
        description_override=None,
    )

    if args.dry_run:
        print(
            json.dumps(
                {
                    "base_url": args.base_url,
                    "ready_users": ready_payloads[:3],
                    "onboarding_users": onboarding_payloads[:3],
                    "ready_count": len(ready_payloads),
                    "onboarding_count": len(onboarding_payloads),
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return

    ready_users: list[CreatedUser] = []
    onboarding_users: list[CreatedUser] = []

    for payload in ready_payloads:
        ready_users.append(
            register_or_login_user(
                base_url=args.base_url,
                payload=payload,
                timeout_seconds=args.timeout_seconds,
            )
        )

    for payload in onboarding_payloads:
        onboarding_users.append(
            register_or_login_user(
                base_url=args.base_url,
                payload=payload,
                timeout_seconds=args.timeout_seconds,
            )
        )

    liker_emails_by_gender = pick_demo_liker_emails(seed_payload)
    demo_tokens = ensure_demo_liker_tokens(
        base_url=args.base_url,
        demo_password=args.demo_password,
        liker_emails_by_gender=liker_emails_by_gender,
        timeout_seconds=args.timeout_seconds,
    )

    for liker_email, target_user_id in build_like_plan(
        users=ready_users,
        liker_emails_by_gender=liker_emails_by_gender,
    ):
        send_like(
            base_url=args.base_url,
            access_token=demo_tokens[liker_email],
            target_user_id=target_user_id,
            timeout_seconds=args.timeout_seconds,
        )

    print(
        json.dumps(
            {
                "base_url": args.base_url,
                "created_ready_users": len(ready_users),
                "created_onboarding_users": len(onboarding_users),
                "likes_sent": len(ready_users) * 2,
                "ready_user_emails": [user.email for user in ready_users],
                "onboarding_user_emails": [user.email for user in onboarding_users],
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
