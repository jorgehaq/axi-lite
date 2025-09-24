#!/bin/bash
set -e

case "$1" in
  up)
    docker compose up --build
    ;;
  down)
    docker compose down -v
    ;;
  test)
    docker compose exec web pytest --cov=app tests/
    ;;
  migrate)
    docker compose exec web python manage.py migrate
    ;;
  shell)
    docker compose exec web bash
    ;;
  *)
    echo "Usage: $0 {up|down|test|migrate|shell}"
    ;;
esac