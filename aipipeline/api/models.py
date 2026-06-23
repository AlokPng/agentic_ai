from django.db import models

# Create your models here.
from django.contrib.auth.models import User
from django.db import models


class ChatMessage(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=10)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)



import uuid

def user_dataset_path(instance, filename):
    return f"user_{instance.user.id}/{uuid.uuid4()}_{filename}"


class Dataset(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)

    file = models.FileField(upload_to=user_dataset_path)

    created_at = models.DateTimeField(auto_now_add=True)

    #  versioning
    parent = models.ForeignKey(
        "self",
        null=True,
        blank=True,
        on_delete=models.SET_NULL
    )

    operation = models.CharField(max_length=100, null=True, blank=True)

    def __str__(self):
        return f"{self.user.username} - {self.id}"