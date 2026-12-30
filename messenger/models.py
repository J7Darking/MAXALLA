from django.conf import settings
from django.core.files.storage import FileSystemStorage
from config.validators import validate_upload
from django.db import models


def private_storage():
    return FileSystemStorage(location=settings.BASE_DIR / "private_media")


class Conversation(models.Model):
    user1 = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="+")
    user2 = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="+")
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["user1", "user2"], name="unique_pair"),
        ]

    @classmethod
    def between(cls, a, b):
        # kichik id doim user1: bir juftlikka bitta suhbat
        first, second = sorted([a, b], key=lambda u: u.pk)
        return cls.objects.get_or_create(user1=first, user2=second)[0]

    def other(self, me):
        return self.user2 if self.user1_id == me.pk else self.user1


class Message(models.Model):
    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name="messages")
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    text = models.TextField(max_length=4000, blank=True)
    file = models.FileField(upload_to="chat/%Y/%m/", storage=private_storage, blank=True,
                            max_length=255, validators=[validate_upload])
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at", "id"]
