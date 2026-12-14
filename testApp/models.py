from django.db import models

# Create your models here.

class Book(models.Model):
    title = models.CharField(max_length=100)       # タイトル（文字列）
    published_at = models.DateTimeField(null=True, blank=True)  # 発行日（日時）