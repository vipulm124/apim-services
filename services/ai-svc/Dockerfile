FROM python:3.11-slim-bullseye

ENV PYTHONUNBUFFERED=1 \
	PORT=8004

WORKDIR /app

# system dependencies for building packages and Postgres client
RUN apt-get update \
    && apt-get install -y --no-install-recommends build-essential libpq-dev gcc ca-certificates curl \
    && rm -rf /var/lib/apt/lists/*

# Copy project metadata first for dependency resolution and cacheability
COPY ai-svc/pyproject.toml /app/

# Copy service source and shared code from the workspace context
COPY ai-svc/ /app/
COPY shared/ /app/shared/

# Install the service dependencies from pyproject.toml for inventory-service
RUN pip install --upgrade pip setuptools wheel \
    && pip install --no-cache-dir .

EXPOSE 8004

HEALTHCHECK --interval=30s --timeout=3s --retries=3 CMD curl -f http://localhost:${PORT}/ || exit 1

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8004"]

