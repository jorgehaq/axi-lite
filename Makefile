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
