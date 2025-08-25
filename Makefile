.PHONY: help build up down logs clean test lint format migrate

help: ## Show this help
	@echo "Available commands:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

build: ## Build Docker images
	docker-compose build

up: ## Start services
	docker-compose up -d

down: ## Stop services
	docker-compose down

logs: ## View application logs
	docker-compose logs -f app

logs-db: ## View database logs
	docker-compose logs -f postgres

clean: ## Clean containers, volumes and images
	docker-compose down -v --rmi all
	docker system prune -f

test: ## Run unit tests
	docker-compose exec app python -m pytest tests/unit/ -v

test-integration: ## Run integration tests
	docker-compose exec app python -m pytest tests/integration/ -v

test-all: ## Run all tests
	docker-compose exec app python -m pytest tests/ -v

test-performance: ## Run performance tests
	docker-compose exec app python -m pytest tests/test_performance.py -v

lint: ## Run linter (flake8)
	docker-compose exec app flake8 src/ tests/

format: ## Format code with black
	docker-compose exec app black src/ tests/

migrate: ## Run database migrations
	docker-compose exec app alembic upgrade head

migrate-create: ## Create new migration
	docker-compose exec app alembic revision --autogenerate -m "$(message)"

shell: ## Open shell in app container
	docker-compose exec app bash

db-shell: ## Open shell in PostgreSQL
	docker-compose exec postgres psql -U etl_user -d sp_api_etl

etl: ## Run complete ETL
	docker-compose exec app python main.py run-etl

extract: ## Extract transactions only
	docker-compose exec app python main.py extract

load: ## Load to database only
	docker-compose exec app python main.py load

summarize: ## Generate summaries
	docker-compose exec app python main.py summarize

status: ## Check system status
	docker-compose exec app python main.py status

health: ## Check application health
	curl -f http://localhost:8000/health || echo "Health check failed"

setup: ## Complete initial setup
	@echo "Setting up project..."
	@if [ ! -f .env ]; then \
		echo "Creating .env file from env.example..."; \
		cp env.example .env; \
		echo "Please edit .env with your credentials"; \
	fi
	@echo "Building Docker images..."
	$(MAKE) build
	@echo "Starting services..."
	$(MAKE) up
	@echo "Waiting for PostgreSQL to be ready..."
	@sleep 10
	@echo "Running migrations..."
	$(MAKE) migrate
	@echo "Setup completed. Use 'make help' to see available commands."

dev: ## Development mode (with real-time logs)
	docker-compose up
