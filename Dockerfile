# ---------- BASE STAGE ----------
FROM python:3.11-slim AS base

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# ---------- DEPENDENCIES STAGE ----------
FROM base AS dependencies

COPY requirements.txt .
RUN pip install --upgrade pip && pip install --no-cache-dir -r requirements.txt

# ---------- FINAL STAGE ----------
FROM base AS final

COPY --from=dependencies /usr/local/lib/python3.11 /usr/local/lib/python3.11
COPY --from=dependencies /usr/local/bin /usr/local/bin
COPY --from=dependencies /usr/local/include /usr/local/include

COPY . .

# Environment setup
ARG ENV=production
ENV ENV=${ENV}

# Expose app port
EXPOSE 8000

# Run with uvicorn
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
