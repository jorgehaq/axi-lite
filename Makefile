```
FILE: Makefile
```

```makefile
# -------------------------------------------------------------------
#  Project Vars
# -------------------------------------------------------------------
PROJECT_NAME=axi-lite
REGION=us-central1
GCP_PROJECT_ID?=$(PROJECT_NAME)

IMAGE=gcr.io/$(GCP_PROJECT_ID)/$(PROJECT_NAME):latest
IMAGE_LOCAL=$(PROJECT_NAME):latest
DOCKERFILE=Dockerfile

# Compose services (see docker-compose.yml)
API_SERVICE=web
DB_SERVICE=db

LOCAL_PORT=8000

# -------------------------------------------------------------------
#  Docker
# -------------------------------------------------------------------
docker-status-origin:
	curl -4 -I --max-time 10 https://registry-1.docker.io/v2/

docker-status:
	docker compose -f docker-compose.yml ps

docker-prune:
	docker system prune -f

docker-rm-old-images:
	docker image prune -af

docker-rm-orphan-volumes:
	docker volume prune -f

docker-dev:
	docker compose -f docker-compose.yml up

docker-dev-build:
	docker compose -f docker-compose.yml up --build

docker-dev-no-cache:
	docker compose -f docker-compose.yml build --no-cache && \
	docker compose -f docker-compose.yml up

docker-down:
	docker compose -f docker-compose.yml down

docker-down-rm-volume:
	docker compose -f docker-compose.yml down -v

docker-info:
	docker ps -s

docker-restart:
	docker compose -f docker-compose.yml restart $(API_SERVICE)

docker-logs:
	docker compose -f docker-compose.yml logs -f $(API_SERVICE)

docker-build:
	docker build -t $(IMAGE_LOCAL) -f $(DOCKERFILE) .

docker-push:
	docker tag $(IMAGE_LOCAL) $(IMAGE)
	docker push $(IMAGE)

# -------------------------------------------------------------------
#  Django Admin
# -------------------------------------------------------------------
local:
	python manage.py runserver 0.0.0.0:$(LOCAL_PORT)

makemigrations:
	python manage.py makemigrations

migrate:
	python manage.py migrate

superuser:
	echo "from django.contrib.auth import get_user_model; \
User=get_user_model(); \
User.objects.filter(username='admin').exists() or \
User.objects.create_superuser('admin','admin@axi-lite.com','admin123')" | python manage.py shell

shell:
	python manage.py shell

# -------------------------------------------------------------------
#  PostgreSQL (via Docker Compose)
# -------------------------------------------------------------------
dev-psql:
	# Requires .env.docker for DB envs
	set -a && . ./.env.docker && \
	docker compose exec -e PGPASSWORD=$$DB_PASSWORD $(DB_SERVICE) \
	psql -U $$DB_USER -d $$DB_NAME

db-status:
	docker compose exec $(DB_SERVICE) pg_isready -U axi -d axilite || true

db-logs:
	docker compose logs -f $(DB_SERVICE)

db-tables:
	set -a && . ./.env.docker && \
	docker compose exec -e PGPASSWORD=$$DB_PASSWORD $(DB_SERVICE) \
	psql -U $$DB_USER -d $$DB_NAME -c "\dt"

# -------------------------------------------------------------------
#  Tests
# -------------------------------------------------------------------
test:
	pytest -v --disable-warnings

test-all:
	pytest -v

# -------------------------------------------------------------------
#  GCP Deploy (Cloud Run + Cloud SQL Postgres)
# -------------------------------------------------------------------
gcp-deploy: docker-build docker-push
	gcloud run deploy $(PROJECT_NAME)-api \
		--image $(IMAGE) \
		--platform managed \
		--region $(REGION) \
		--allow-unauthenticated \
		--add-cloudsql-instances $(GCP_PROJECT_ID):$(REGION):$(PROJECT_NAME)-db \
		--set-env-vars DJANGO_SETTINGS_MODULE=axi.settings.prod \
		--set-env-vars SECRET_KEY=$$SECRET_KEY \
		--set-env-vars DEBUG=$$DEBUG \
		--set-env-vars DB_HOST=$$DB_HOST \
		--set-env-vars DB_PORT=$$DB_PORT \
		--set-env-vars DB_NAME=$$DB_NAME \
		--set-env-vars DB_USER=$$DB_USER \
		--set-env-vars DB_PASSWORD=$$DB_PASSWORD

gcp-deploy-sql:
	gcloud sql instances create $(PROJECT_NAME)-db \
	  --database-version=POSTGRES_15 \
	  --tier=db-f1-micro \
	  --region=$(REGION)
	gcloud sql databases create axilite --instance=$(PROJECT_NAME)-db
	# Requires DB_USER/DB_PASSWORD exported in your shell
	gcloud sql users set-password $$DB_USER --instance=$(PROJECT_NAME)-db --password=$$DB_PASSWORD

# -------------------------------------------------------------------
#  Utilities
# -------------------------------------------------------------------
vars:
	@echo "PROJECT_NAME=$(PROJECT_NAME)"
	@echo "GCP_PROJECT_ID=$(GCP_PROJECT_ID)"
	@echo "REGION=$(REGION)"
	@echo "IMAGE=$(IMAGE)"
	@echo "API_SERVICE=$(API_SERVICE) DB_SERVICE=$(DB_SERVICE)"
```

 
