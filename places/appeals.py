from pathlib import Path

from django import forms
from django.contrib.auth.decorators import login_required
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render

from .models import Appeal, Resident


class AppealForm(forms.ModelForm):
    class Meta:
        model = Appeal
        fields = ["title", "text", "file"]


class AnswerForm(forms.ModelForm):
    class Meta:
        model = Appeal
        fields = ["status", "reply"]


def visible(resident, user):
    items = Appeal.objects.filter(mahalla=resident.mahalla)
    return items if resident.is_vakil else items.filter(author=user)


@login_required
def appeals(request):
    resident = Resident.objects.filter(user=request.user).first()
    if not resident:
        return redirect("places")
    form = AppealForm()
    if request.method == "POST":
        appeal_id = request.POST.get("appeal_id", "")
        if appeal_id:
            if not (resident.is_vakil and appeal_id.isdigit()):
                raise Http404
            appeal = get_object_or_404(visible(resident, request.user), pk=appeal_id)
            answer = AnswerForm(request.POST, instance=appeal)
            if answer.is_valid():
                answer.save()
            return redirect("appeals")
        form = AppealForm(request.POST, request.FILES)
        if form.is_valid():
            form.instance.mahalla = resident.mahalla
            form.instance.author = request.user
            form.save()
            return redirect("appeals")
    return render(request, "places/appeals.html", {
        "form": form, "items": visible(resident, request.user)[:50],
        "is_vakil": resident.is_vakil, "statuses": Appeal.Status.choices,
        "page": "appeals",
    })


@login_required
def appeal_file(request, appeal_id):
    resident = Resident.objects.filter(user=request.user).first()
    if not resident:
        raise Http404
    appeal = get_object_or_404(visible(resident, request.user).exclude(file=""), pk=appeal_id)
    return FileResponse(appeal.file.open("rb"), as_attachment=True,
                        filename=Path(appeal.file.name).name)
