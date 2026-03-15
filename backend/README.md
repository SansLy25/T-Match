# Local development

Fast local backend loop:

```bash
make dev
```

What this does:

- starts `postgres` and `minio` via Docker only,
- syncs Python dependencies with `uv` if needed,
- applies Alembic migrations,
- runs FastAPI locally with `uvicorn --reload`.

Useful commands:

```bash
make dev-deps-up
make dev-deps-down
```

Default local ports:

- Postgres: `5433`
- MinIO API: `9000`
- MinIO console: `9001`
- Backend API: `8000` by default

You can override them with `DEV_POSTGRES_PORT`, `DEV_MINIO_PORT`, `DEV_MINIO_CONSOLE_PORT`, and `DEV_BACKEND_PORT`.

If `8000` is busy, the script picks the next free backend port and prints it before startup.

## API overview

Base path: `/api/v1`

Authentication:
- Protected endpoints require `Authorization: Bearer <access_token>`.
- Registration requires `public_key`. This key is later returned in chat payloads so clients can encrypt messages end-to-end on the client side.

### Auth

`POST /users/auth/register`

Request:

```json
{
  "first_name": "Anna",
  "second_name": "Ivanova",
  "gender": "FEMALE",
  "age": 28,
  "city": "Moscow",
  "email": "anna@example.com",
  "in_bank_id": "bank-user-1",
  "public_key": "base64-or-pem-public-key",
  "description": "About me",
  "photo_file_keys": ["anna-photo"],
  "password": "Password123!"
}
```

Response:

```json
{
  "user": {
    "id": "uuid",
    "first_name": "Anna",
    "second_name": "Ivanova",
    "email": "anna@example.com",
    "public_key": "base64-or-pem-public-key",
    "description": "About me",
    "photo_file_keys": ["anna-photo"],
    "ready_to_give": true
  },
  "tokens": {
    "access_token": "jwt",
    "refresh_token": "jwt"
  }
}
```

`POST /users/auth/login`

```json
{
  "email": "anna@example.com",
  "password": "Password123!"
}
```

`POST /users/token/refresh`

```json
{
  "refresh_token": "jwt"
}
```

### Profile

`GET /users/profile`

Returns current user profile including `public_key`.

`PATCH /users/profile`

Updates:
- `description`
- `photo_file_keys`

`PATCH /users/profile/android-push-token`

Request:

```json
{
  "token": "fcm-registration-token"
}
```

To clear the token:

```json
{
  "token": null
}
```

### Recommendations

`GET /recommendations`

Response:

```json
{
  "candidates": [
    {
      "user_id": "uuid",
      "first_name": "Oleg",
      "second_name": "Petrov",
      "age": 29,
      "city": "Moscow",
      "description": "Bio",
      "photo_file_keys": ["oleg-photo"],
      "explanation": ["shared cafes"]
    }
  ],
  "ml_used": true
}
```

### Interactions

`POST /interactions/actions`

Used for `LIKE`, `DISLIKE`, `BLOCK`.

Request:

```json
{
  "target_user_id": "uuid",
  "action": "LIKE"
}
```

Response:

```json
{
  "is_match": true,
  "match_id": "uuid",
  "matched_user_id": "uuid",
  "chat_id": "uuid"
}
```

Notes:
- `is_match=false` means no mutual like yet.
- `chat_id` is returned only when a chat is created from a new match.
- `BLOCK` closes an existing chat by moving it to `BLOCKED`.

`POST /interactions/reports`

```json
{
  "target_user_id": "uuid",
  "reason": "SPAM",
  "comment": "optional"
}
```

`GET /interactions/matches`

Returns the current user's matches.

### Chats

Chats are created automatically on mutual `LIKE`.

Chat status:
- `OPEN`: sending messages is allowed.
- `BLOCKED`: sending messages is forbidden.

Messages are stored as opaque `cipher_text`. The backend does not decrypt them.

`GET /chats`

Response:

```json
[
  {
    "chat_id": "uuid",
    "status": "OPEN",
    "counterpart": {
      "user_id": "uuid",
      "first_name": "Oleg",
      "second_name": "Petrov",
      "photo_file_keys": ["oleg-photo"],
      "public_key": "counterpart-public-key"
    },
    "created_at": "2026-03-15T12:00:00Z",
    "updated_at": "2026-03-15T12:05:00Z"
  }
]
```

`GET /chats/{chat_id}`

Response:

```json
{
  "chat_id": "uuid",
  "status": "OPEN",
  "counterpart": {
    "user_id": "uuid",
    "first_name": "Oleg",
    "second_name": "Petrov",
    "photo_file_keys": ["oleg-photo"],
    "public_key": "counterpart-public-key"
  },
  "messages": [
    {
      "message_id": "uuid",
      "sender_user_id": "uuid",
      "created_at": "2026-03-15T12:06:00Z",
      "cipher_text": "encrypted-payload"
    }
  ],
  "created_at": "2026-03-15T12:00:00Z",
  "updated_at": "2026-03-15T12:06:00Z"
}
```

`POST /chats/{chat_id}/messages`

Request:

```json
{
  "cipher_text": "encrypted-payload"
}
```

Response:

```json
{
  "message_id": "uuid",
  "created_at": "2026-03-15T12:06:00Z"
}
```

`DELETE /chats/{chat_id}`

Deletes the chat and its messages for both participants.

## Push notifications

Currently implemented:
- `chat_created` notification is sent when a new chat is created after a mutual like.

Currently not implemented:
- push notification on every new incoming message.

If you want, the next step is to add `message_received` push on `POST /chats/{chat_id}/messages`.
