from django.db import models
from django.db.models import JSONField

# Create your models here.
class TelegramAlert(models.Model):
    keyword = models.CharField(max_length=100)
    message_text = models.TextField()
    sender_username = models.CharField(max_length=255, null=True, blank=True)
    telegram_id = models.CharField(max_length=255, null=True, blank=True)
    date_detected = models.DateTimeField(auto_now_add=True)
    chat_name = models.CharField(max_length=255, null=True, blank=True)
    severity = models.IntegerField(default=1)
    entities = models.JSONField(blank=True, null=True)

    def __str__(self):
        return f"Alert: {self.keyword} from {self.sender_username}"
    
class AlertKeyword(models.Model):
    word = models.CharField(max_length=100, unique=True)
    severity_score = models.IntegerField(default=1)  # 1 = low, 5 = high

    def __str__(self):
        return f"{self.word} ({self.severity_score})"

    
