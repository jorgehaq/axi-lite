from django.urls import path, include
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns = [
    path('api/v1/auth/', include('apps.auth.urls')),
    path('api/v1/datasets/', include('apps.datasets.urls')),
    path('api/v1/health/', include('apps.health.urls')),
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema')),
]