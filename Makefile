# Makefile for managing the Audio Transcription Service

.PHONY: start stop restart

start:
	@echo "Starting services..."
	@docker compose up --build -d

stop:
	@echo "Stopping services..."
	@docker compose down -v --remove-orphans -t 5

restart:
	@echo "Restarting services..."
	@docker compose restart
