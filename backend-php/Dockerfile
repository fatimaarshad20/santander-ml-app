# syntax=docker/dockerfile:1
# Multi-stage build for the PHP REST API (primary backend).
# PHP serves the HTTP API; it calls inference.py (Python) to run the model.

# ---------- Stage 1: builder - install Python deps into an isolated venv ----------
FROM python:3.13-slim AS builder

ENV PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

COPY backend/requirements.txt /tmp/requirements.txt
RUN pip install --upgrade pip \
    && pip install -r /tmp/requirements.txt

# ---------- Stage 2: runtime - PHP + venv + API code + model ----------
FROM python:3.13-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/opt/venv/bin:$PATH" \
    SANTANDER_PYTHON=/opt/venv/bin/python

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
       php-cli \
       libgomp1 \
    && rm -rf /var/lib/apt/lists/*

COPY --from=builder /opt/venv /opt/venv

WORKDIR /app
COPY backend-php/inference.py ./inference.py
COPY backend-php/public ./public
COPY backend/models/model_bundle.joblib ./models/model_bundle.joblib

# Run as a non-root user.
RUN useradd --create-home --uid 10001 appuser && chown -R appuser /app
USER appuser

EXPOSE 8000

CMD ["php", "-S", "0.0.0.0:8000", "-t", "/app/public", "/app/public/index.php"]
