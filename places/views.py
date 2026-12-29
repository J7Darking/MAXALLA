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
