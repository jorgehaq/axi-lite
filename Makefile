# ===================================================================
# PROJECT CONFIGURATION
# ===================================================================
PROJECT_NAME=axi-lite
REGION=us-central1
GCP_PROJECT_ID?=$(PROJECT_NAME)

IMAGE=gcr.io/$(GCP_PROJECT_ID)/$(PROJECT_NAME):latest
IMAGE_LOCAL=$(PROJECT_NAME):latest
DOCKERFILE=docker/Dockerfile

API_CONTAINER=axi-lite-api
DB_CONTAINER=axi-lite-db
API_PORT=8000

# ===================================================================
# AMBIENTE 1: DOCKER DEVELOPMENT
# Usa: .env.docker, docker-compose.local.yml
# Todo corre en contenedores Docker
# ===================================================================

docker-dev:
	@echo "🐳 Levantando ambiente Docker (sin rebuild)..."
	docker compose -f docker-compose.local.yml up

docker-dev-build:
	@echo "🐳 Levantando ambiente Docker (con rebuild)..."
	docker compose -f docker-compose.local.yml up --build

docker-superuser:
	@echo "👤 Creando superuser en contenedor Docker..."
	docker exec -it $(API_CONTAINER) python manage.py shell -c \
	"from django.contrib.auth import get_user_model; \
	User = get_user_model(); \
	User.objects.filter(username='admin').delete(); \
	User.objects.create_superuser('admin','admin@axi.com','admin123')"

docker-dev-no-cache:
	@echo "🐳 Rebuild completo sin cache..."
	docker compose -f docker-compose.local.yml build --no-cache && \
	docker compose -f docker-compose.local.yml up

docker-down:
	@echo "🛑 Deteniendo contenedores Docker..."
	docker compose -f docker-compose.local.yml down

docker-down-rm-volume:
	@echo "🛑 Deteniendo y eliminando volúmenes..."
	docker compose -f docker-compose.local.yml down -v

docker-status:
	@echo "📊 Estado contenedores Docker:"
	docker compose -f docker-compose.local.yml ps

docker-logs:
	@echo "📋 Logs API Docker:"
	docker compose -f docker-compose.local.yml logs -f web

docker-logs-db:
	@echo "📋 Logs DB Docker:"
	docker compose -f docker-compose.local.yml logs -f db

docker-restart:
	@echo "🔄 Reiniciando API Docker..."
	docker restart $(API_CONTAINER)

docker-info:
	@echo "ℹ️  Info contenedores:"
	docker ps -s

# PostgreSQL desde Docker
docker-psql:
	@echo "🐘 Conectando a PostgreSQL en Docker..."
	set -a && . ./.env.docker && \
	docker compose -f docker-compose.local.yml exec -e PGPASSWORD=$$DB_PASSWORD db \
	psql -U $$DB_USER -d $$DB_NAME

docker-db-status:
	@echo "🔍 Estado PostgreSQL Docker:"
	docker exec $(DB_CONTAINER) pg_isready -U axi -d axilite || true

docker-db-tables:
	@echo "📊 Tablas en PostgreSQL Docker:"
	set -a && . ./.env.docker && \
	docker compose -f docker-compose.local.yml exec -e PGPASSWORD=$$DB_PASSWORD db \
	psql -U $$DB_USER -d $$DB_NAME -c "\dt"

docker-network-create:
	docker network create axi-network

docker-network-inspect:
	docker network inspect axi-network


# Migrations
docker-makemigrations:
	docker compose -f docker-compose.local.yml exec web python manage.py makemigrations

docker-makemigrations-name:
	@read -p "App name: " app; \
	read -p "Migration name: " name; \
	docker compose -f docker-compose.local.yml exec web python manage.py makemigrations $$app --name $$name

docker-migrate:
	docker compose -f docker-compose.local.yml exec web python manage.py migrate

docker-migrate-show:
	docker compose -f docker-compose.local.yml exec web python manage.py showmigrations




# ===================================================================
# AMBIENTE 2: HOST DEVELOPMENT
# Usa: .env.host
# Django/pytest en host, PostgreSQL en Docker
# Prerequisito: Docker DB corriendo (make docker-dev-db-only)
# ===================================================================

# Solo levantar DB (para desarrollo en host)
docker-dev-db-only:
	@echo "🐘 Levantando solo PostgreSQL para desarrollo en host..."
	docker compose -f docker-compose.local.yml up db -d

# Django commands en host
host-migrate:
	@echo "🔄 Aplicando migraciones desde host..."
	set -a && . ./.env.host && python manage.py migrate

host-makemigrations:
	@echo "📝 Creando migraciones desde host..."
	set -a && . ./.env.host && python manage.py makemigrations

host-superuser:
	@echo "👤 Creando superuser desde host (admin/admin@axi.com/admin123)..."
	set -a && . ./.env.host && echo "from django.contrib.auth import get_user_model; \
	User=get_user_model(); \
	User.objects.filter(username='admin').exists() or \
	User.objects.create_superuser('admin','admin@axi.com','admin123')" | python manage.py shell

host-shell:
	@echo "🐍 Abriendo Django shell desde host..."
	set -a && . ./.env.host && python manage.py shell

host-runserver:
	@echo "🚀 Ejecutando Django en host:$(API_PORT)..."
	set -a && . ./.env.host && python manage.py runserver 0.0.0.0:$(API_PORT)

# Tests desde host
host-test:
	@echo "🧪 Ejecutando unit tests desde host..."
	set -a && . ./.env.host && pytest -v --disable-warnings -m "not integration" --cov=apps --cov=axi --cov-report=term-missing

host-test-integration:
	@echo "🧪 Ejecutando integration tests desde host..."
	set -a && . ./.env.host && TEST_BASE_URL=http://localhost:$(API_PORT) pytest -v --disable-warnings -m "integration"

host-test-all:
	@echo "🧪 Ejecutando todos los tests desde host..."
	set -a && . ./.env.host && TEST_BASE_URL=http://localhost:$(API_PORT) pytest -v --cov=apps --cov=axi --cov-report=term-missing

host-test-coverage:
	@echo "📊 Tests con coverage HTML desde host..."
	set -a && . ./.env.host && pytest --cov=apps --cov=axi --cov-report=html
	@echo "✅ Reporte en: htmlcov/index.html"

# ===================================================================
# AMBIENTE 3: ACT (GitHub Actions Local)
# Usa: .github/workflows/ci.yml
# Simula CI localmente con Docker
# Prerequisito: act instalado, otros ambientes detenidos
# ===================================================================

act-list:
	@echo "📋 Workflows disponibles:"
	act -l

act-push:
	@echo "🚀 Simulando GitHub Actions (push event)..."
	act push

act-push-verbose:
	@echo "🚀 Simulando GitHub Actions con logs detallados..."
	act push -v

act-push-dryrun:
	@echo "🔍 Dry-run GitHub Actions (sin ejecutar)..."
	act push -n

act-pr:
	@echo "🚀 Simulando GitHub Actions (pull_request event)..."
	act pull_request

act-clean:
	@echo "🧹 Limpiando contenedores act..."
	docker system prune -f

# ===================================================================
# AMBIENTE 4: GCP DEPLOY (Producción)
# Usa: .env.prod (variables en comandos)
# Despliega a Google Cloud Platform
# ===================================================================

gcp-build:
	@echo "🏗️  Building imagen Docker para GCP..."
	docker build -t $(IMAGE_LOCAL) -f $(DOCKERFILE) .

gcp-push:
	@echo "📤 Subiendo imagen a Google Container Registry..."
	docker tag $(IMAGE_LOCAL) $(IMAGE)
	docker push $(IMAGE)

gcp-deploy-sql:
	@echo "🐘 Creando Cloud SQL PostgreSQL..."
	gcloud sql instances create $(PROJECT_NAME)-db \
		--database-version=POSTGRES_15 \
		--tier=db-f1-micro \
		--region=$(REGION)
	@echo "📝 Creando base de datos axilite..."
	gcloud sql databases create axilite --instance=$(PROJECT_NAME)-db
	@echo "🔑 Configurando password usuario axi..."
	gcloud sql users set-password axi --instance=$(PROJECT_NAME)-db --password=$$DB_PASSWORD


gcp-create-bucket:
	@echo "📦 Creando bucket GCS..."
	gsutil mb -p $(GCP_PROJECT_ID) -c STANDARD -l $(REGION) gs://axi-lite-datasets
	gsutil iam ch serviceAccount:$(GCP_PROJECT_ID)@cloudbuild.gserviceaccount.com:objectAdmin gs://axi-lite-datasets

gcp-deploy-api: gcp-build gcp-push
	@echo "🚀 Desplegando API a Cloud Run..."
	gcloud run deploy $(PROJECT_NAME)-api \
		--image $(IMAGE) \
		--platform managed \
		--region $(REGION) \
		--allow-unauthenticated \
		--add-cloudsql-instances $(GCP_PROJECT_ID):$(REGION):$(PROJECT_NAME)-db \
		--set-env-vars DJANGO_SETTINGS_MODULE=axi.settings.prod \
		--set-env-vars GS_BUCKET_NAME=axi-lite-datasets \
		--set-env-vars SECRET_KEY=$$SECRET_KEY \
		--set-env-vars DEBUG=False \
		--set-env-vars DB_HOST=/cloudsql/$(GCP_PROJECT_ID):$(REGION):$(PROJECT_NAME)-db \
		--set-env-vars DB_PORT=5432 \
		--set-env-vars DB_NAME=axilite \
		--set-env-vars DB_USER=axi \
		--set-env-vars DB_PASSWORD=$$DB_PASSWORD \
		--set-env-vars ALLOWED_HOSTS=$$CLOUD_RUN_URL

gcp-deploy-all: gcp-deploy-sql gcp-deploy-api gcp-create-bucket
	@echo "✅ Deploy completo a GCP"

# ===================================================================
# UTILITIES (Común a todos los ambientes)
# ===================================================================

vars:
	@echo "PROJECT_NAME=$(PROJECT_NAME)"
	@echo "GCP_PROJECT_ID=$(GCP_PROJECT_ID)"
	@echo "REGION=$(REGION)"
	@echo "IMAGE=$(IMAGE)"
	@echo "IMAGE_LOCAL=$(IMAGE_LOCAL)"
	@echo "API_CONTAINER=$(API_CONTAINER)"
	@echo "DB_CONTAINER=$(DB_CONTAINER)"
	@echo "API_PORT=$(API_PORT)"

clean-docker:
	@echo "🧹 Limpieza Docker..."
	docker system prune -f

clean-docker-all:
	@echo "🧹 Limpieza completa Docker (imágenes, volúmenes)..."
	docker system prune -af
	docker volume prune -f

clean-python:
	@echo "🧹 Limpieza Python cache..."
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	rm -rf .pytest_cache
	rm -rf htmlcov
	rm -f .coverage

help:
	@echo "════════════════════════════════════════════════════════════════"
	@echo "  AXI-LITE - Makefile Commands"
	@echo "════════════════════════════════════════════════════════════════"
	@echo ""
	@echo "🐳 AMBIENTE 1: DOCKER DEVELOPMENT"
	@echo "  docker-dev              - Levantar ambiente completo"
	@echo "  docker-dev-build        - Levantar con rebuild"
	@echo "  docker-dev-no-cache     - Rebuild sin cache"
	@echo "  docker-down             - Detener contenedores"
	@echo "  docker-down-rm-volume   - Detener y borrar volúmenes"
	@echo "  docker-status           - Ver estado contenedores"
	@echo "  docker-logs             - Ver logs API"
	@echo "  docker-logs-db          - Ver logs DB"
	@echo "  docker-psql             - Conectar a PostgreSQL"
	@echo "  docker-db-tables        - Ver tablas DB"
	@echo ""
	@echo "💻 AMBIENTE 2: HOST DEVELOPMENT"
	@echo "  docker-dev-db-only      - Levantar solo DB para host"
	@echo "  host-migrate            - Aplicar migraciones"
	@echo "  host-makemigrations     - Crear migraciones"
	@echo "  host-superuser          - Crear superuser"
	@echo "  host-shell              - Django shell"
	@echo "  host-runserver          - Django runserver"
	@echo "  host-test               - Unit tests"
	@echo "  host-test-integration   - Integration tests"
	@echo "  host-test-all           - Todos los tests"
	@echo "  host-test-coverage      - Tests con HTML coverage"
	@echo ""
	@echo "🎬 AMBIENTE 3: ACT (GitHub Actions Local)"
	@echo "  act-list                - Listar workflows"
	@echo "  act-push                - Simular push event"
	@echo "  act-push-verbose        - Simular con logs detallados"
	@echo "  act-push-dryrun         - Dry-run sin ejecutar"
	@echo "  act-pr                  - Simular pull request"
	@echo "  act-clean               - Limpiar contenedores act"
	@echo ""
	@echo "☁️  AMBIENTE 4: GCP DEPLOY"
	@echo "  gcp-build               - Build imagen Docker"
	@echo "  gcp-push                - Push imagen a GCR"
	@echo "  gcp-deploy-sql          - Crear Cloud SQL"
	@echo "  gcp-deploy-api          - Deploy API a Cloud Run"
	@echo "  gcp-deploy-all          - Deploy completo"
	@echo ""
	@echo "🛠️  UTILITIES"
	@echo "  vars                    - Ver variables proyecto"
	@echo "  clean-docker            - Limpiar Docker"
	@echo "  clean-docker-all        - Limpiar Docker completo"
	@echo "  clean-python            - Limpiar cache Python"
	@echo "  help                    - Ver esta ayuda"
	@echo ""
	@echo "════════════════════════════════════════════════════════════════"

.PHONY: docker-dev docker-dev-build docker-dev-no-cache docker-down \
        docker-down-rm-volume docker-status docker-logs docker-logs-db \
        docker-restart docker-info docker-psql docker-db-status docker-db-tables \
        docker-dev-db-only host-migrate host-makemigrations host-superuser \
        host-shell host-runserver host-test host-test-integration host-test-all \
        host-test-coverage act-list act-push act-push-verbose act-push-dryrun \
        act-pr act-clean gcp-build gcp-push gcp-deploy-sql gcp-deploy-api \
        gcp-deploy-all vars clean-docker clean-docker-all clean-python help

.DEFAULT_GOAL := help
