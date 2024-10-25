# Django

## Getting started

Run the development server (the server is accessible at [http://localhost:8000](http://localhost:8000)):
```bash
docker-compose up --build
```

## Development

Install the project dependencies:
```bash
pip install poetry
pip install pre-commit
make install
```

Install pre-commit hooks:
```bash
make install.pre_commit
```

Run the dev container to work within the docker container environment:
```bash
docker-compose build dev
docker-compose run --rm dev
make all  # to check if everything is working
cd src && python manage.py runserver 0.0.0.0:8000  # to run the server inside the container
```


## Useful commands

Run all the checks:
```bash
make all
```

Format the code:
```bash
make format
```

Check the code formatting:
```bash
make format_check
```

Lint the code:
```bash
make static
```

Test the code:
```bash
make test
```

Test the code with coverage report:
```bash
make test_coverage
```

Scan the code:
```bash
make scan
```

Run pre-commit hooks:
```bash
make pre_commit
```


## Project structure

- `Dockerfile` - a dockerfile.
- `docker-compose.yml` - a docker compose file only for the local deployment. For the production deployment it is not used.
- `Makefile` - a collection of useful scripts for development.
- `README.md` - a documentation about the project.
- `pyproject.toml` - a meta file for poetry.
- `poetry.lock` - a lock file for poetry.
- `src/*` - source code.
- `docker/*` - docker staffs.
- `.gitignore` - a gitignore file specifies intentionally untracked files that git should ignore.
- `.pre-commit-config.yaml` - a config file for pre-commit which is installed after `make init`.
- `.flake8` - a config file for flake8.
- `.mypy.ini` - a config file for mypy.
- `.isort.cfg` - a config file for isort.
- `.pytest.ini` - a config file for pytest.
- `.safety-policy.yml` - a config file for safety.
