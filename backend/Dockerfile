FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        libgomp1 \
        ca-certificates \
    && rm -rf /var/lib/apt/lists/*

COPY backend/requirements.lock.txt /app/backend/requirements.lock.txt

RUN python -m pip install \
    -r /app/backend/requirements.lock.txt

COPY backend/ /app/backend/

RUN groupadd --gid 10001 neuroroute \
    && useradd \
        --uid 10001 \
        --gid 10001 \
        --create-home \
        neuroroute \
    && mkdir -p \
        /app/data/documents \
        /app/data/processed/chroma \
        /home/neuroroute/.cache \
    && chown -R neuroroute:neuroroute \
        /app \
        /home/neuroroute

ENV HOME=/home/neuroroute

WORKDIR /app/backend

USER neuroroute

EXPOSE 8000

CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1"]