from django.db import models
from django.contrib.auth.models import User


class Dataset(models.Model):
    id = models.BigAutoField(primary_key=True)
    tenant_id = models.CharField(max_length=100, db_index=True)
    owner = models.ForeignKey(User, on_delete=models.CASCADE)

    # Archivo
    name = models.CharField(max_length=255)
    file = models.FileField(upload_to="datasets/{tenant_id}/") 
    file_size = models.BigIntegerField()

    # Schema pre-calculado
    columns_schema = models.JSONField(default=dict)
    row_count = models.IntegerField(default=0)
    column_count = models.IntegerField(default=0)
    summary_stats = models.JSONField(default=dict)

    # Audit
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=["tenant_id", "owner"]),
        ]
