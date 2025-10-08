from django.urls import path
from .views import DatasetUploadView, dataset_summary, dataset_trend, dataset_preview

urlpatterns = [
    path("upload/", DatasetUploadView.as_view(), name="dataset-upload"),
    path("<int:pk>/summary/", dataset_summary, name="dataset-summary"),
    path("<int:pk>/trend/", dataset_trend, name="dataset-trend"),
    path("<int:pk>/preview/", dataset_preview, name="dataset-preview"),
]