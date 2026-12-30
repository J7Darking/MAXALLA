from messenger.models import private_storage
from config.validators import validate_upload
from django.conf import settings
from django.db import models

U = settings.AUTH_USER_MODEL


class Mahalla(models.Model):
    name = models.CharField("nomi", max_length=100)
    district = models.CharField("tuman", max_length=100)

    def __str__(self):
        return f"{self.name} ({self.district})"


class Resident(models.Model):
    user = models.OneToOneField(U, on_delete=models.CASCADE)
    mahalla = models.ForeignKey(Mahalla, on_delete=models.PROTECT)
    is_vakil = models.BooleanField("mahalla vakili", default=False)


class Choyxona(models.Model):
    mahalla = models.ForeignKey(Mahalla, on_delete=models.CASCADE)
    name = models.CharField("nomi", max_length=100)
    address = models.CharField("manzil", max_length=200)
    capacity = models.PositiveIntegerField("sig'imi", default=20)
    manager = models.ForeignKey(U, null=True, blank=True, on_delete=models.SET_NULL, verbose_name="mas'ul")

    def __str__(self):
        return self.name


class Booking(models.Model):
    SLOTS = [("m", "Ertalab"), ("d", "Tushlik"), ("e", "Kechki")]
    STATUS = [("new", "Kutilmoqda"), ("ok", "Tasdiqlandi"), ("no", "Rad etildi")]
    choyxona = models.ForeignKey(Choyxona, on_delete=models.CASCADE)
    user = models.ForeignKey(U, on_delete=models.CASCADE)
    date = models.DateField("sana")
    slot = models.CharField("vaqt", max_length=1, choices=SLOTS)
    phone = models.CharField("telefon", max_length=20)
    status = models.CharField(max_length=3, choices=STATUS, default="new")

    class Meta:
        ordering = ["date", "slot"]
        constraints = [models.UniqueConstraint(
            fields=["choyxona", "date", "slot"], condition=~models.Q(status="no"), name="one_booking")]


class Announcement(models.Model):
    mahalla = models.ForeignKey(Mahalla, on_delete=models.CASCADE)
    author = models.ForeignKey(U, on_delete=models.PROTECT)
    title = models.CharField("sarlavha", max_length=150)
    text = models.TextField("matn", max_length=3000)
    file = models.FileField("fayl", upload_to="announcements/%Y/%m/", storage=private_storage, blank=True, validators=[validate_upload])
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]


class Appeal(models.Model):
    class Status(models.TextChoices):
        NEW = "new", "Yangi"
        ACCEPTED = "accepted", "Qabul qilindi"
        DONE = "done", "Bajarildi"

    mahalla = models.ForeignKey(Mahalla, on_delete=models.CASCADE)
    author = models.ForeignKey(U, on_delete=models.CASCADE)
    title = models.CharField("sarlavha", max_length=150)
    text = models.TextField("matn", max_length=3000)
    file = models.FileField("fayl", upload_to="appeals/%Y/%m/", storage=private_storage,
                            blank=True, max_length=255, validators=[validate_upload])
    status = models.CharField("holat", max_length=10, choices=Status.choices, default=Status.NEW)
    reply = models.TextField("javob", max_length=3000, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]
