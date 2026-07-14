.PHONY: install dev test run docker

install:
	python -m pip install -r requirements-dev.txt

dev run:
	uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

test:
	pytest -q

docker:
	docker compose up --build
