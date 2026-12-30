from django import forms
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from .models import Announcement, Resident


class AnnouncementForm(forms.ModelForm):
    class Meta:
        model = Announcement
        fields = ["title", "text", "file"]


@login_required
def news(request):
    resident = Resident.objects.filter(user=request.user).first()
    if not resident:
        return redirect("places")
    form = None
    if resident.is_vakil:
        form = AnnouncementForm(request.POST or None, request.FILES or None)
        if form.is_valid():
            form.instance.mahalla = resident.mahalla
            form.instance.author = request.user
            form.save()
            return redirect("news")
    return render(request, "places/news.html", {
        "mahalla": resident.mahalla, "form": form,
        "items": Announcement.objects.filter(mahalla=resident.mahalla)[:50],
    })
