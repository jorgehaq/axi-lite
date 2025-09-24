# Run Django app in local dev (uses axi.settings.local)
local:
	python manage.py runserver 0.0.0.0:8000

# Apply migrations
migrate:
	python manage.py migrate

# Create a superuser
superuser:
	python manage.py createsuperuser

# Run tests with pytest
test:
	pytest -v --disable-warnings

# Open Django shell
shell:
	python manage.py shell
