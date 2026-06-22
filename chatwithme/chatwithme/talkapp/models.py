from django.db import models

from django.contrib.auth.models import User

# Create your models here.
class FriendRequest(models.Model):
    sender = models.ForeignKey(User, related_name="sent_requests", on_delete=models.CASCADE)
    receiver = models.ForeignKey(User, related_name="received_requests", on_delete=models.CASCADE)
    status = models.CharField(
        max_length=10,
        choices=[("pending", "Pending"), ("accepted", "Accepted"), ("declined", "Declined")],
        default="pending",
    )

    def __str__(self):
        return f"{self.sender} -> {self.receiver} ({self.status})"
    

class Chat(models.Model):
    chatcontent=models.TextField(max_length=5000)

    class Meta:
        db_table='all chats'