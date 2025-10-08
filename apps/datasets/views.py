import os
import pandas as pd
from django.conf import settings
from django.db import connection
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from .models import Dataset
from .serializers import DatasetSerializer, FileUploadSerializer

# DESPUÉS (v2.0.0):
@api_view(["POST"])
@permission_classes([IsAuthenticated])
def upload_view(request):
    # Validar tamaño ANTES del serializer
    file = request.FILES.get('file')
    if file and file.size > 100 * 1024 * 1024:
        return Response({"error": "File too large"}, status=400)

    serializer = FileUploadSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    file = serializer.validated_data["file"]
    tenant_id = request.headers.get("X-Tenant-ID", "default")
    
    # Leer con pandas
    df = pd.read_csv(file)
    
    # Pre-calcular schema
    columns_schema = {
        col: str(df[col].dtype) 
        for col in df.columns
    }
    
    # Pre-calcular stats
    numeric_df = df.select_dtypes(include=['number'])
    summary_stats = {}
    if not numeric_df.empty:
        desc = numeric_df.describe()
        summary_stats = desc.to_dict()
    
    # Guardar ✅
    dataset = Dataset.objects.create(
        tenant_id=tenant_id,
        owner=request.user,
        name=file.name,
        file=file,  # Django FileField maneja storage
        file_size=file.size,
        columns_schema=columns_schema,
        row_count=len(df),
        column_count=len(df.columns),
        summary_stats=summary_stats
    )
    
    return Response({
        "id": dataset.id,
        "name": dataset.name,
        "row_count": dataset.row_count,
        "columns": list(columns_schema.keys())
    }, status=201)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def dataset_summary(request, pk):
    try:
        dataset = Dataset.objects.get(pk=pk, owner=request.user)
    except Dataset.DoesNotExist:
        return Response({"error": "Dataset not found"}, status=status.HTTP_404_NOT_FOUND)

    # Usar stats pre-calculadas
    return Response(dataset.summary_stats)



@api_view(["GET"])
@permission_classes([IsAuthenticated])
def dataset_trend(request, pk):
    try:
        dataset = Dataset.objects.get(pk=pk, owner=request.user)
    except Dataset.DoesNotExist:
        return Response({"error": "Dataset not found"}, status=status.HTTP_404_NOT_FOUND)

    df = pd.read_csv(dataset.file)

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


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def dataset_preview(request, pk):
    dataset = Dataset.objects.get(pk=pk, owner=request.user)
    df = pd.read_csv(dataset.file)

    columns = [{"name": col, "type": str(df[col].dtype)} for col in df.columns]
    rows = df.head(5).to_dict('records')

    return Response({
        "columns": columns,
        "rows": rows
    })


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def dataset_schema(request, pk):
    """Schema para AIDE integration"""
    dataset = get_object_or_404(Dataset, pk=pk, owner=request.user)
    
    return Response({
        "dataset_id": dataset.id,
        "name": dataset.name,
        "row_count": dataset.row_count,
        "columns": [
            {"name": col, "type": dtype}
            for col, dtype in dataset.columns_schema.items()
        ]
    })


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def download_csv(request, pk):
    """Download CSV para AIDE"""
    dataset = get_object_or_404(Dataset, pk=pk, owner=request.user)
    
    response = HttpResponse(dataset.file, content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="{dataset.name}"'
    return response


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def list_datasets(request):
    """Listar datasets del tenant"""
    tenant_id = request.headers.get("X-Tenant-ID", "default")
    
    datasets = Dataset.objects.filter(
        tenant_id=tenant_id,
        owner=request.user
    ).order_by('-uploaded_at')
    
    return Response({
        "datasets": [
            {
                "id": ds.id,
                "name": ds.name,
                "row_count": ds.row_count,
                "column_count": ds.column_count,
                "uploaded_at": ds.uploaded_at
            }
            for ds in datasets
        ]
    })