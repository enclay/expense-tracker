FROM python:3.11.18-slim-trixie AS base

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

FROM base AS dependencies

ENV VIRTUAL_ENV=/opt/app-venv \
    PATH="/opt/app-venv/bin:$PATH" \
    POETRY_NO_INTERACTION=1

RUN python -m venv /opt/poetry \
    && /opt/poetry/bin/pip install --no-cache-dir poetry==2.4.1 \
    && python -m venv --without-pip "$VIRTUAL_ENV"

COPY pyproject.toml poetry.lock ./
RUN /opt/poetry/bin/poetry check --lock \
    && /opt/poetry/bin/poetry install --only main --no-root

FROM base AS runtime

RUN apt-get update \
    && apt-get upgrade -y \
    && apt-get install -y --no-install-recommends sqlite3 tzdata \
    && rm -rf /var/lib/apt/lists/* \
    && python -m pip uninstall -y pip setuptools wheel

ENV PATH="/opt/app-venv/bin:$PATH"

COPY --from=dependencies /opt/app-venv /opt/app-venv
COPY bot/ bot/
COPY migrations/ migrations/
COPY scripts/migrate.py scripts/migrate.py

CMD ["sh", "-c", "python -c 'from scripts.migrate import apply_migrations; apply_migrations()' && exec python -c 'from bot.main import main; main()'"]
