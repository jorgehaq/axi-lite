from .base import *
import os

DEBUG = False
ALLOWED_HOSTS = ["*"]

# Storage GCS para producción
USE_GCS = os.getenv("USE_GCS", "false").lower() == "true"

if USE_GCS:
    DEFAULT_FILE_STORAGE = 'storages.backends.gcloud.GoogleCloudStorage'
    GS_BUCKET_NAME = os.getenv("GS_BUCKET_NAME", "axi-lite-datasets")
    GS_PROJECT_ID = os.getenv("GCP_PROJECT_ID")
else:
    MEDIA_ROOT = BASE_DIR / "media"
    MEDIA_URL = "/media/"