from django.db import models
from django.contrib.auth.models import User
from django.core.validators import FileExtensionValidator

class Note(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=100)
    file = models.FileField(upload_to='notes/', validators=[FileExtensionValidator(['pdf'])])

# Create your models here.
