from rest_framework import serializers
from .models import Dataset

class DatasetSerializer(serializers.ModelSerializer):
    class Meta:
        model = Dataset
        fields = ["id", "tenant_id", "owner", "name", "file", "row_count", "columns_schema", "uploaded_at"]
        read_only_fields = ["id", "uploaded_at", "owner"]


class FileUploadSerializer(serializers.Serializer):
    file = serializers.FileField()

    def validate_file(self, value):
        if not value.name.endswith('.csv'):
            raise serializers.ValidationError("Only CSV files allowed")
        return value

