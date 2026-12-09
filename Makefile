.PHONY: up down restart ps logs psql pull-models sync verify lab

include .env
export

up:
	docker compose up -d

down:
	docker compose down

restart:
	docker compose restart

ps:
	docker compose ps

logs:
	docker compose logs -f

psql:
	docker compose exec postgres psql -U $(POSTGRES_USER) -d $(or $(DB),$(POSTGRES_DB))

pull-models:
	docker compose exec ollama ollama pull $(OLLAMA_CHAT_MODEL)
	docker compose exec ollama ollama pull $(OLLAMA_EMBED_MODEL)

sync:
	uv sync

verify:
	uv run python scripts/verify_env.py

lab:
	uv run jupyter lab
