.PHONY: help build up down restart logs shell-backend shell-frontend shell-db migrate seed clean test

# Default target
help:
	@echo "Available commands:"
	@echo "  make build          - Build Docker images"
	@echo "  make up             - Start all services"
	@echo "  make down           - Stop all services"
	@echo "  make restart        - Restart all services"
	@echo "  make logs           - View logs from all services"
	@echo "  make logs-backend   - View backend logs"
	@echo "  make logs-frontend  - View frontend logs"
	@echo "  make shell-backend  - Open shell in backend container"
	@echo "  make shell-frontend - Open shell in frontend container"
	@echo "  make shell-db       - Open PostgreSQL shell"
	@echo "  make migrate        - Run database migrations"
	@echo "  make migrate-create - Create new migration (usage: make migrate-create MESSAGE='description')"
	@echo "  make seed           - Seed database with sample problems"
	@echo "  make clean          - Remove containers, volumes, and images"
	@echo "  make test           - Run tests (if implemented)"

# Docker commands
build:
	docker-compose build

up:
	docker-compose up -d

down:
	docker-compose down

restart:
	docker-compose restart

logs:
	docker-compose logs -f

logs-backend:
	docker-compose logs -f backend

logs-frontend:
	docker-compose logs -f frontend

# Shell access
shell-backend:
	docker-compose exec backend /bin/bash

shell-frontend:
	docker-compose exec frontend /bin/sh

shell-db:
	docker-compose exec db psql -U postgres -d leetcode_analysis

# Database commands
migrate:
	docker-compose exec backend alembic upgrade head

migrate-create:
	@if [ -z "$(MESSAGE)" ]; then \
		echo "Error: MESSAGE is required. Usage: make migrate-create MESSAGE='description'"; \
		exit 1; \
	fi
	docker-compose exec backend alembic revision --autogenerate -m "$(MESSAGE)"

migrate-rollback:
	docker-compose exec backend alembic downgrade -1

seed:
	docker-compose exec backend python scripts/seed_problems.py

# Cleanup
clean:
	docker-compose down -v
	docker-compose rm -f

clean-all: clean
	docker system prune -f

# Development shortcuts
dev-backend:
	docker-compose up backend

dev-frontend:
	docker-compose up frontend

dev:
	docker-compose up

# Testing (placeholder for future)
test:
	@echo "Tests not yet implemented"

test-backend:
	docker-compose exec backend pytest

test-frontend:
	docker-compose exec frontend npm test

# Database utilities
db-reset:
	docker-compose exec backend alembic downgrade base
	docker-compose exec backend alembic upgrade head
	docker-compose exec backend python scripts/seed_problems.py

db-backup:
	docker-compose exec db pg_dump -U postgres leetcode_analysis > backup_$(shell date +%Y%m%d_%H%M%S).sql

db-restore:
	@echo "Usage: docker-compose exec -T db psql -U postgres leetcode_analysis < backup_file.sql"

# Health checks
health:
	@echo "Checking service health..."
	@curl -s http://localhost:8000/health | python -m json.tool || echo "Backend not responding"
	@curl -s http://localhost:3000 > /dev/null && echo "Frontend: OK" || echo "Frontend not responding"

