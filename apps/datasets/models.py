from django.db import models
from django.contrib.auth.models import User

class Dataset(models.Model):
    id = models.BigAutoField(primary_key=True)
    tenant_id = models.CharField(max_length=100, default="default")
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name="datasets")
    name = models.CharField(max_length=255)
    file_path = models.CharField(max_length=500)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} (tenant={self.tenant_id})"
