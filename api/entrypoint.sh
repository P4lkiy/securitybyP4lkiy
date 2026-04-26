#!/bin/bash
#!/bin/bash

echo "Waiting for postgres..."
while ! nc -z postgres 5432; do
  sleep 1
done
echo "Postgres is ready!"

echo "Running migrations..."
alembic upgrade head

echo "Starting API..."
uvicorn main:app --host 0.0.0.0 --port 8000