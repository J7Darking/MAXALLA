#!/usr/bin/env bash
# MAXALLA: mahalla, choyxona va bron
set -e
[ -d messenger ] || { echo "cd ~/MAXALLA"; exit 1; }
[ -d places ] && { echo "places allaqachon bor"; exit 1; }
python manage.py startapp places
T=places/templates/places; mkdir -p $T
printf '\nINSTALLED_APPS += ["places"]\n' >> config/settings.py
sed -i 's|    path("", include("messenger.urls")),|    path("choyxona/", include("places.urls")),\n&|' config/urls.py

cat > places/models.py << 'EOF'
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
EOF

cat > places/admin.py << 'EOF'
from django.contrib import admin
from .models import Booking, Choyxona, Mahalla, Resident

admin.site.register([Mahalla, Resident, Choyxona, Booking])
EOF

cat > places/urls.py << 'EOF'
from django.urls import path
from . import views

urlpatterns = [
    path("", views.index, name="places"),
    path("<int:pk>/", views.detail, name="choyxona"),
    path("bron/<int:pk>/<str:status>/", views.decide, name="decide"),
]
EOF

cat > places/views.py << 'EOF'
from django import forms
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .models import Booking, Choyxona, Mahalla, Resident


class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ["date", "slot", "phone"]
        widgets = {"date": forms.DateInput(attrs={"type": "date"})}

    def clean_date(self):
        date = self.cleaned_data["date"]
        if date < timezone.localdate():
            raise forms.ValidationError("O'tgan sanaga bron qilib bo'lmaydi.")
        return date


@login_required
def index(request):
    resident = Resident.objects.filter(user=request.user).first()
    if not resident:
        if request.method == "POST":
            mahalla = get_object_or_404(Mahalla, pk=request.POST.get("mahalla") or 0)
            Resident.objects.create(user=request.user, mahalla=mahalla)
            return redirect("places")
        return render(request, "places/join.html", {"mahallas": Mahalla.objects.all()})
    return render(request, "places/index.html", {
        "mahalla": resident.mahalla,
        "places": Choyxona.objects.filter(mahalla=resident.mahalla),
        "mine": Booking.objects.filter(user=request.user),
        "incoming": Booking.objects.filter(choyxona__manager=request.user, status="new"),
    })


@login_required
def detail(request, pk):
    place = get_object_or_404(Choyxona, pk=pk, mahalla__resident__user=request.user)
    form = BookingForm(request.POST or None)
    if form.is_valid():
        form.instance.choyxona = place
        form.instance.user = request.user
        try:
            with transaction.atomic():
                form.save()
            return redirect("places")
        except IntegrityError:
            form.add_error(None, "Bu vaqt band.")
    busy = Booking.objects.filter(choyxona=place, date__gte=timezone.localdate()).exclude(status="no")
    return render(request, "places/detail.html", {"place": place, "form": form, "busy": busy})


@require_POST
@login_required
def decide(request, pk, status):
    booking = get_object_or_404(Booking, pk=pk, choyxona__manager=request.user, status="new")
    if status in ("ok", "no"):
        booking.status = status
        booking.save()
    return redirect("places")
EOF

cat > $T/join.html << 'EOF'
{% extends "messenger/base.html" %}
{% block body %}
<form class="box" method="post">
  {% csrf_token %}
  <h3>Mahallangizni tanlang</h3><br>
  <select name="mahalla" required>{% for m in mahallas %}<option value="{{ m.pk }}">{{ m }}</option>{% endfor %}</select>
  <br><br><button class="btn">Saqlash</button>
</form>
{% endblock %}
EOF

cat > $T/index.html << 'EOF'
{% extends "messenger/base.html" %}
{% block body %}
<div class="box" style="max-width:600px;margin-top:20px">
  <p><a href="{% url 'chat_list' %}">← Chat</a></p>
  <h2>{{ mahalla.name }} choyxonalari</h2>
  {% for p in places %}<a class="person" href="{% url 'choyxona' p.pk %}"><b>{{ p.name }}</b><br>{{ p.address }}</a>
  {% empty %}<p>Hozircha choyxona qo'shilmagan.</p>{% endfor %}
  <br><h3>Mening bronlarim</h3>
  {% for b in mine %}<p>{{ b.choyxona }}: {{ b.date|date:"d.m.Y" }}, {{ b.get_slot_display }}: {{ b.get_status_display }}</p>
  {% empty %}<p>Yo'q</p>{% endfor %}
  {% if incoming %}<br><h3>Yangi so'rovlar</h3>{% endif %}
  {% for b in incoming %}
    <p>{{ b.choyxona }}: {{ b.date|date:"d.m.Y" }}, {{ b.get_slot_display }}, {{ b.user }}, {{ b.phone }}</p>
    <form method="post" action="{% url 'decide' b.pk 'ok' %}">{% csrf_token %}<button>Tasdiqlash</button></form>
    <form method="post" action="{% url 'decide' b.pk 'no' %}">{% csrf_token %}<button>Rad etish</button></form>
  {% endfor %}
</div>
{% endblock %}
EOF

cat > $T/detail.html << 'EOF'
{% extends "messenger/base.html" %}
{% block body %}
<div class="box" style="margin-top:20px">
  <p><a href="{% url 'places' %}">← Orqaga</a></p>
  <h2>{{ place.name }}</h2>
  <p>{{ place.address }} · {{ place.capacity }} kishilik</p>
  <p><a target="_blank" href="https://yandex.uz/maps/?text={{ place.address|urlencode }}">Xaritada ko'rish</a></p><br>
  <form method="post">{% csrf_token %}{{ form.as_p }}<button class="btn">Bron qilish</button></form>
  <br><h3>Band vaqtlar</h3>
  {% for b in busy %}<p>{{ b.date|date:"d.m.Y" }}, {{ b.get_slot_display }}</p>{% empty %}<p>Hammasi bo'sh</p>{% endfor %}
</div>
{% endblock %}
EOF

# Chat: faqat o'z mahallasidagilar ko'rinadi
sed -i 's|return User.objects.filter(is_active=True).exclude(pk=me.pk).order_by("username")|return User.objects.filter(is_active=True, resident__mahalla__resident__user=me).exclude(pk=me.pk).order_by("username")|' messenger/views.py
sed -i 's|other = get_object_or_404(User.objects.filter(~Q(pk=request.user.pk), is_active=True), pk=user_id)|other = get_object_or_404(sidebar(request.user), pk=user_id)|' messenger/views.py
sed -i "s|<header>MAXALLA$|<header><a href=\"{% url 'places' %}\">Choyxonalar</a>|" messenger/templates/messenger/chat.html

python manage.py makemigrations places
python manage.py migrate
echo "Tayyor"