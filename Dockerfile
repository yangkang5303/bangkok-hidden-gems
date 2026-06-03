# ── Build stage (optional: install system deps) ────────────────
FROM python:3.12-slim AS base

WORKDIR /app

# System deps (minimal)
RUN apt-get update && \
    apt-get install -y --no-install-recommends curl && \
    rm -rf /var/lib/apt/lists/*

# ── Production stage ──────────────────────────────────────────
FROM base AS production

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    FLASK_ENV=production

WORKDIR /app

# Install Python deps (cache layers)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt gunicorn==22

# Copy app code
COPY app.py seed_data.py ./
COPY templates/ templates/
COPY public/ public/

# Create non-root user
RUN groupadd -r bkkhidden && useradd -r -g bkkhidden bkkhidden
RUN chown -R bkkhidden:bkkhidden /app
USER bkkhidden

EXPOSE 5000

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD curl -f http://localhost:5000/ || exit 1

CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "4", "--access-logfile", "-", "app:app"]
