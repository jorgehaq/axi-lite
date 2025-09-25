from rest_framework import serializers
from .models import Dataset

class DatasetSerializer(serializers.ModelSerializer):
    class Meta:
        model = Dataset
        fields = ["id", "tenant_id", "owner", "name", "file_path", "uploaded_at"]
        read_only_fields = ["id", "uploaded_at", "owner"]

