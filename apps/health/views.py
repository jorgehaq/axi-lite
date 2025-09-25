# apps/health/views.py
from rest_framework.views import APIView
from rest_framework.response import Response
from django.db import connection
from django.conf import settings
import os

class HealthCheckView(APIView):
    def get(self, request):
        health = {"status": "ok"}

        # DB check
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1;")
            health["database"] = "ok"
        except Exception as e:
            health["database"] = f"error: {str(e)}"
            health["status"] = "degraded"

        # Storage check (media folder exists)
        media_path = settings.MEDIA_ROOT
        if os.path.exists(media_path):
            health["storage"] = "ok"
        else:
            health["storage"] = "missing"
            health["status"] = "degraded"

        return Response(health)
