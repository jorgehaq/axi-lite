import os
import pandas as pd
from django.conf import settings
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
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



@api_view(["GET"])
@permission_classes([IsAuthenticated])
def dataset_summary(request, pk):
    try:
        dataset = Dataset.objects.get(pk=pk, owner=request.user)
    except Dataset.DoesNotExist:
        return Response({"error": "Dataset not found"}, status=status.HTTP_404_NOT_FOUND)

    df = pd.read_csv(dataset.file_path)
    summary = df.describe().to_dict()
    return Response(summary)



@api_view(["GET"])
@permission_classes([IsAuthenticated])
def dataset_trend(request, pk):
    try:
        dataset = Dataset.objects.get(pk=pk, owner=request.user)
    except Dataset.DoesNotExist:
        return Response({"error": "Dataset not found"}, status=status.HTTP_404_NOT_FOUND)

    df = pd.read_csv(dataset.file_path)

    # guess date column
    date_col = None
    for col in df.columns:
        if "date" in col.lower():
            date_col = col
            break

    if not date_col:
        return Response({"error": "No date column found"}, status=status.HTTP_400_BAD_REQUEST)

    df[date_col] = pd.to_datetime(df[date_col], errors="coerce")
    trend = df.groupby(df[date_col].dt.date).size()
    trend = {str(date): int(count) for date, count in trend.items()}

    return Response({"trend": trend})