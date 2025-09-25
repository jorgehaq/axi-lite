import os
from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from .models import Dataset
from .serializers import DatasetSerializer

class DatasetUploadView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        file = request.FILES.get("file")
        if not file or not file.name.endswith(".csv"):
            return Response({"error": "Only CSV files allowed"}, status=status.HTTP_400_BAD_REQUEST)

        tenant_id = request.headers.get("X-Tenant-ID", "default")
        save_path = os.path.join(settings.MEDIA_ROOT, file.name)

        with open(save_path, "wb+") as dest:
            for chunk in file.chunks():
                dest.write(chunk)

        dataset = Dataset.objects.create(
            tenant_id=tenant_id,
            owner=request.user,
            name=file.name,
            file_path=save_path,
        )
        return Response(DatasetSerializer(dataset).data, status=status.HTTP_201_CREATED)
