# Crop Wizards Makefile

.PHONY: help setup dev test build deploy clean

help: ## Show this help message
	@echo "Crop Wizards - Available commands:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

setup: ## Initialize development environment
	@echo "Setting up Crop Wizards development environment..."
	python -m venv venv
	. venv/bin/activate && pip install --upgrade pip
	. venv/bin/activate && pip install -r BACKEND/requirements.txt
	. venv/bin/activate && pip install -r FRONTEND/gradio_app/requirements.txt
	cp env.example .env
	@echo "Please configure .env file with your API keys"
	@echo "Run 'make dev' to start development servers"

dev: ## Start development servers
	@echo "Starting Crop Wizards development environment..."
	docker-compose -f INFRASTRUCTURE/docker/docker-compose.yml up -d postgres redis
	sleep 5
	. venv/bin/activate && python BACKEND/main.py &
	. venv/bin/activate && python FRONTEND/gradio_app/app.py &
	@echo "Backend: http://localhost:8000"
	@echo "Frontend: http://localhost:7860"
	@echo "API Docs: http://localhost:8000/docs"

test: ## Run all tests
	@echo "Running tests..."
	. venv/bin/activate && python -m pytest TESTS/ -v --cov=BACKEND --cov-report=html

test-unit: ## Run unit tests only
	@echo "Running unit tests..."
	. venv/bin/activate && python -m pytest TESTS/unit/ -v

test-integration: ## Run integration tests
	@echo "Running integration tests..."
	. venv/bin/activate && python -m pytest TESTS/integration/ -v

test-e2e: ## Run end-to-end tests
	@echo "Running E2E tests..."
	. venv/bin/activate && python -m pytest TESTS/e2e/ -v

lint: ## Run linting
	@echo "Running linting..."
	. venv/bin/activate && flake8 BACKEND/ FRONTEND/gradio_app/
	. venv/bin/activate && black --check BACKEND/ FRONTEND/gradio_app/
	. venv/bin/activate && isort --check-only BACKEND/ FRONTEND/gradio_app/

format: ## Format code
	@echo "Formatting code..."
	. venv/bin/activate && black BACKEND/ FRONTEND/gradio_app/
	. venv/bin/activate && isort BACKEND/ FRONTEND/gradio_app/

build: ## Build Docker images
	@echo "Building Docker images..."
	docker build -f INFRASTRUCTURE/docker/Dockerfile.backend -t cropwizards-backend .
	docker build -f INFRASTRUCTURE/docker/Dockerfile.frontend -t cropwizards-frontend .
	docker build -f INFRASTRUCTURE/docker/Dockerfile.worker -t cropwizards-worker .

deploy-local: ## Deploy locally with Docker Compose
	@echo "Deploying locally..."
	docker-compose -f INFRASTRUCTURE/docker/docker-compose.yml up -d

deploy-k8s: ## Deploy to Kubernetes
	@echo "Deploying to Kubernetes..."
	kubectl apply -f INFRASTRUCTURE/kubernetes/

migrate: ## Run database migrations
	@echo "Running database migrations..."
	. venv/bin/activate && alembic upgrade head

seed: ## Seed database with sample data
	@echo "Seeding database..."
	. venv/bin/activate && python SCRIPTS/seed_data.py

backup: ## Backup database
	@echo "Backing up database..."
	. venv/bin/activate && python SCRIPTS/backup.sh

clean: ## Clean up development files
	@echo "Cleaning up..."
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type d -name ".pytest_cache" -delete
	rm -rf htmlcov/
	rm -rf .coverage
	rm -rf dist/
	rm -rf build/

security: ## Run security scans
	@echo "Running security scans..."
	. venv/bin/activate && bandit -r BACKEND/
	. venv/bin/activate && safety check

load-test: ## Run load tests
	@echo "Running load tests..."
	. venv/bin/activate && locust -f TESTS/load/locustfile.py --host=http://localhost:8000

monitor: ## Start monitoring stack
	@echo "Starting monitoring stack..."
	docker-compose -f INFRASTRUCTURE/monitoring/docker-compose.yml up -d

stop: ## Stop all services
	@echo "Stopping all services..."
	docker-compose -f INFRASTRUCTURE/docker/docker-compose.yml down
	docker-compose -f INFRASTRUCTURE/monitoring/docker-compose.yml down
	pkill -f "python BACKEND/main.py"
	pkill -f "python FRONTEND/gradio_app/app.py"
