help: ## display this help message
	@echo "Please use \`make <target>' where <target> is one of"
	@grep '^[a-zA-Z]' ${MAKEFILE_LIST} | sort | awk -F ':.*?## ' 'NF==2 {printf "\033[36m  %-25s\033[0m %s\n", $$1, $$2}'


# Install
install.poetry:  ## install poetry
	pip install poetry
	poetry self add poetry-plugin-export

install.dependencies:  ## install dependencies
	poetry install --with dev

install.pre-commit: install.poetry  ## install pre-commit
	poetry run pre-commit install

install: install.poetry install.dependencies install.pre-commit ## install


# Edit
format:  ## format
	poetry run black src
	poetry run isort src


# Code check
lint.black:  ## run black
	poetry run black --check src

lint.isort:  ## run isort
	poetry run isort src --check-only

lint.flake8:  ## run flake8
	poetry run flake8 src

lint.mypy:  ## run mypy
	poetry run mypy src

lint: lint.black lint.isort lint.flake8 lint.mypy  ## run lint

test.pytest:  ## run pytest
	poetry run pytest --cov-report term-missing --cov=. src

test: test.pytest  ## run tests

scan.safety:  ## run safety
	poetry export --without-hashes -f requirements.txt | safety check --policy-file .safety-policy.yml --full-report --stdin

scan.semgrep:  ## run semgrep
	poetry run semgrep --config "p/bandit" --config "p/owasp-top-ten" src

scan: scan.safety scan.semgrep  ## run scan

pre-commit:  ## run pre-commit
	pre-commit run --all-files

all: lint test scan  ## run all


# Run
dev.start: ## start dev server
	poetry run uvicorn app.main:app --app-dir=./src --host 0.0.0.0 --port 8000 --reload


# Docker
docker.compose.build:  ## docker compose build
	docker compose build

docker.compose.up: docker.compose.build ## docker compose up
	docker compose up

docker.compose.up.d: docker.compose.build ## docker compose up -d
	docker compose up -d

docker.compose.down: ## docker compose down
	docker compose down

docker.compose.down.volumes: ## docker compose down -v
	docker compose down -v

docker.compose.run.bash.%: docker.compose.build ## docker compose run <service-name> bash
	docker compose run $* bash


# CI/CD
ci.job.install: install.poetry install.dependencies ## ci job install
ci.job.lint: lint ## ci job lint
ci.job.test: test ## ci job test
ci.job.scan: scan ## ci job scan


# Flags
.PHONY: *
