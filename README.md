# Django

Initialize the project:

```bash
make install
```

## Getting started

Use the help command to see the available commands in Makefile:
```bash
make help
```

Run the development server (the server is accessible at [http://localhost:8000](http://localhost:8000)):
```bash
make dev.start
```

Run the development server using docker compose (the server is accessible at [http://localhost:8000](http://localhost:8000)):
```bash
make docker.compose.up
```

## Project structure

- `.gitignore` - a gitignore file specifies intentionally untracked files that git should ignore.
- `.pre-commit-config.yaml` - a config file for pre-commit which is installed after `make init`.
- `Dockerfile` - a dockerfile.
- `docker-compose.yml` - a docker compose file only for the local deployment. For the production deployment it is not used.
- `Makefile` - a collection of useful scripts for development.
- `README.md` - a documentation about the project.
- `pyproject.toml` - a meta file for poetry.
- `poetry.lock` - a lock file for poetry.
- `src/*` - source code.
- `docker/*` - docker staffs.
- `docker/commands/entrypoint.sh` - entrypoint script.
- `docker/commands/start.sh` - starting script.
