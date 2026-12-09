# syntax=docker/dockerfile:1

# 1. Base image: slim Python runtime (keeps image smaller than full Debian)
FROM python:3.11-slim AS runtime

# 2. Prevent .pyc files and buffer stdout/stderr immediately for logs
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

# 3. Install only needed system packages and clean up apt lists in the same layer
# (Add build tools like gcc only if a Python package requires compiling C extensions)
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# 4. Copy dependencies before application code so code edits reuse the dependency layer
COPY requirements.txt .
RUN pip install -r requirements.txt

# 5. Create a non-root user and switch to it before copying/running app code
RUN addgroup --system appgroup \
    && adduser --system --ingroup appgroup appuser

# 6. Copy application code last (most frequently changed) with proper ownership
COPY --chown=appuser:appgroup . .

USER appuser

# 7. Exec-form CMD so Celery receives SIGTERM directly on shutdown
# Replace `app.celery_app` with your actual Celery app module path if different
CMD ["celery", "-A", "worker:celery_app", "worker", "--loglevel=info"]