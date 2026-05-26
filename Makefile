.PHONY: help install dev prod docker-build docker-up docker-down test clean

help:
	@echo "Travel Planner API - Available commands"
	@echo "========================================"
	@echo "make install      - Install dependencies"
	@echo "make dev          - Run development server"
	@echo "make prod         - Run production server"
	@echo "make docker-build - Build Docker image"
	@echo "make docker-up    - Start services with docker-compose"
	@echo "make docker-down  - Stop services with docker-compose"
	@echo "make db-init      - Initialize database"
	@echo "make clean        - Clean up generated files"

install:
	pip install --upgrade pip
	pip install -r requirements.txt

dev:
	uvicorn main:app --reload --host 0.0.0.0 --port 8000

prod:
	uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4

docker-build:
	docker build -t travel-planner-api:latest .

docker-up:
	docker-compose up -d

docker-down:
	docker-compose down

docker-logs:
	docker-compose logs -f travel-planner-api

db-init:
	python -c "from database import init_db; init_db(); print('Database initialized')"

db-clean:
	rm -f travel_planner.db

clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	rm -rf .pytest_cache
	rm -rf htmlcov
	rm -f .coverage

lint:
	flake8 . --max-line-length=120 --exclude=venv,__pycache__

format:
	black . --line-length=120
