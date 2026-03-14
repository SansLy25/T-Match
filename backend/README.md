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
