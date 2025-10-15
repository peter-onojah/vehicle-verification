from django.db import models
from django.contrib.auth import get_user_model

class LoginAttempt(models.Model):
    username = models.CharField(max_length=150)
    ip_address = models.GenericIPAddressField()
    user_agent = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=10, choices=(
        ('success', 'Success'),
        ('failed', 'Failed'),
    ))
    
    def __str__(self):
        return f"{self.username} - {self.status} - {self.timestamp}"