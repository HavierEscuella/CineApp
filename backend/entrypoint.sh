#!/bin/sh
set -e

if [ -d alembic ]; then
  alembic upgrade head
fi

if [ -f scripts/seed.py ]; then
  python -m scripts.seed
fi

exec uvicorn app.main:app --host 0.0.0.0 --port 8000
