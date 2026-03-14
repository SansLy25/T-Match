dev:
	./scripts/dev-backend.sh

dev-deps-up:
	docker compose -f docker-compose.dev.yml up -d postgres minio

dev-deps-down:
	docker compose -f docker-compose.dev.yml stop postgres minio
