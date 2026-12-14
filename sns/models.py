from django.db import models
from django.contrib.auth.models import User

class Post(models.Model):
    class Meta:
        app_label = 'sns'

    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    
    # 1. Postモデルに likes フィールドを追加
    likes = models.ManyToManyField(User, related_name='liked_posts', blank=True)

    def total_likes(self):
            return self.likes.count()
    def __str__(self):
        return f'{self.author.username}: {self.content[:20]}'

# 2. Comment モデルを末尾に新規追加
class Comment(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.author.username}: {self.text[:20]}'