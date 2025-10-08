from django.urls import path
from .views import (
    upload_view,
    dataset_summary,
    dataset_trend,
    dataset_preview,
    dataset_schema,
    download_csv,
    list_datasets
)

urlpatterns = [
    path("upload/", upload_view, name="dataset-upload"),
    path("", list_datasets, name="dataset-list"),
    path("<int:pk>/summary/", dataset_summary, name="dataset-summary"),
    path("<int:pk>/trend/", dataset_trend, name="dataset-trend"),
    path("<int:pk>/preview/", dataset_preview, name="dataset-preview"),
    path("<int:pk>/schema/", dataset_schema, name="dataset-schema"),
    path("<int:pk>/download/", download_csv, name="dataset-download"),
]