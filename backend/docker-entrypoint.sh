#!/bin/sh
set -e

echo "==> Running database migrations..."
python manage.py migrate --noinput

echo "==> Collecting static files..."
python manage.py collectstatic --noinput 2>/dev/null || true

if [ "${RUN_SEED}" = "true" ]; then
  echo "==> Seeding demo data (users, courses, skills)..."
  python manage.py seed || echo "Seed skipped or already done."
fi

echo "==> Starting server..."
exec "$@"
