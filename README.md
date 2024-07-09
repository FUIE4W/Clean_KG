# Django

## Initialization from [Django template](https://gitlab.amigoid.com/amigoid/templates/stack/django)

Use the following commands to copy the template and set to a new repository:

```bash
git clone git@gitlab.amigoid.com:amigoid/templates/stack/django.git
cd django
git remote rename origin template-origin
git remote add origin <repository-url>
git push --set-upstream origin main
```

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

## Deployment

1. Add Gitlab CI Variable `AWS_ECR_REPOSITORY_NAME` in `dev`/`prod` environment for AWS ECR initialization on CI/CD.
2. Add `helm/values.dev.yaml`/`helm/values.yaml` to set up service configs for Kubernetes deployment (e.g. [example.yaml](https://gitlab.amigoid.com/amigoid/infra/cicd-images/deployers/kubernetes/-/blob/main/deployer/helm/values/example.yaml)).
3. Add `.gitlab-ci.yml` with the following content to set up CI/CD jobs (visit [gitlab-ci template](https://gitlab.amigoid.com/amigoid/templates/gitlab-ci/-/blob/main/service-django.gitlab-ci.yml) for more information about CI/CD jobs).
```yaml
include:
  - project: 'amigoid/templates/gitlab-ci'
    ref: main
    file: 'service-django.gitlab-ci.yml'

dev-deployer-kubernetes:
  variables:
    DEPLOYER_HELM_NAME: '<unqiue project name>'
    DEPLOYER_HELM_VALUES: '<path to helm values, e.g. helm/values.dev.yaml>'

prod-deployer-kubernetes:
  variables:
    DEPLOYER_HELM_NAME: '<unqiue project name>'
    DEPLOYER_HELM_VALUES: '<path to helm values, e.g. helm/values.yaml>'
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
