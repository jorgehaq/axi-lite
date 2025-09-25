# Run Django app in local dev (uses axi.settings.local)
local:
	python manage.py runserver 0.0.0.0:8000

# Apply migrations
migrate:
	python manage.py makemigrations
	python manage.py migrate

# Create a superuser
superuser-manual:
	python manage.py createsuperuser

superuser:
	echo "from django.contrib.auth import get_user_model; User = get_user_model(); User.objects.filter(username='admin').exists() or User.objects.create_superuser('admin', 'admin@axi-lite.com', 'admin123')" | python manage.py shell

test-all:
	pytest -v

test-auth:
	pytest apps/auth/tests.py -v

test-health:
	pytest apps/health/tests.py -v

test-datasets:
	pytest apps/datasets/tests.py -v

# Run tests with pytest
test:
	pytest -v --disable-warnings

# Open Django shell
shell:
	python manage.py shell






# run docker

docker-build:
	docker build -t axi-lite:multistage .

docker-build-weight:
	docker images axi-lite:multistage

docker-run-container:
	docker run -p 8000:8000 axi-lite:multistage

docker-remove-container:
	docker rm bc9cbb50

docker-down:
	docker compose down -v

docker-up:
	docker compose up --build

docker-postgres-healthcheck:
	docker inspect --format='{{json .State.Health}}' axi-lite-db-1 | jq


docker-logs-web:
	docker compose logs -f web

docker-stop-web:
	docker compose stop web

docker-vars:
	docker compose run --rm web env | grep DB_HOST