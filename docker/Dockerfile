ARG PYTHON_VERSION

FROM python:$PYTHON_VERSION

## Base setup
ENV LANG C.UTF-8
ENV LC_ALL C.UTF-8
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONFAULTHANDLER 1
ENV PYTHONUNBUFFERED 1
ENV ROOT /app
ENV PYTHONPATH "${PYTHONPATH}:/app/src/"

WORKDIR $ROOT

RUN apt-get update \
  && apt-get install -y --no-install-recommends gettext \
  && apt-get clean

# Install poetry
RUN pip install poetry

# Poetry configs
RUN poetry config virtualenvs.create false

# Install packages
COPY pyproject.toml poetry.lock $ROOT/
RUN poetry install --no-root --no-dev

# Add commands
COPY docker/commands $ROOT/commands
RUN chmod +x $ROOT/commands/*
ENV PATH="$ROOT/commands:$PATH"

ADD src $ROOT/src

WORKDIR $ROOT/src

ENTRYPOINT [ "entrypoint.sh" ]
CMD [ "start.sh" ]
