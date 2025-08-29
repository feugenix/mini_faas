lint:
	poetry run ruff check --fix api-gateway task-service worker
	poetry run ruff format api-gateway task-service worker
