# ── Base image ────────────────────────────────────────────────────────────
FROM python:3.11-slim

# Metadata
LABEL maintainer="Ashish Kumar"
LABEL description="Console-based Snake and Ladder game"

# ── Working directory ──────────────────────────────────────────────────────
WORKDIR /app

# ── Install dependencies first (layer-cache friendly) ─────────────────────
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# ── Copy source code ───────────────────────────────────────────────────────
COPY src/       ./src/
COPY config/    ./config/
COPY main.py    .


ENTRYPOINT ["python", "main.py"]
