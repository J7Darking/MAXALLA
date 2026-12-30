from pathlib import Path

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.http import FileResponse
from config.validators import validate_upload
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .models import Conversation, Message

User = get_user_model()


def sidebar(me):
    return User.objects.filter(is_active=True, resident__mahalla__resident__user=me).exclude(pk=me.pk).order_by("username")


@login_required
def chat_list(request):
    return render(request, "messenger/chat.html", {"people": sidebar(request.user)})


@login_required
def chat(request, user_id):
    other = get_object_or_404(sidebar(request.user), pk=user_id)
    conversation = Conversation.between(request.user, other)
    error = ""
    if request.method == "POST":
        text = request.POST.get("text", "").strip()[:4000]
        upload = request.FILES.get("file")
        if upload:
            try:
                validate_upload(upload)
            except ValidationError as e:
                error = e.messages[0]
        if not error and (text or upload):
            conversation.messages.create(sender=request.user, text=text, file=upload or "")
            conversation.save()
        if not error:
            return redirect("chat", user_id=other.pk)
    return render(request, "messenger/chat.html", {
        "people": sidebar(request.user),
        "other": other,
        "error": error,
        "chat_messages": conversation.messages.all(),
    })


@login_required
def chat_file(request, message_id):
    mine = Q(conversation__user1=request.user) | Q(conversation__user2=request.user)
    message = get_object_or_404(Message.objects.filter(mine).exclude(file=""), pk=message_id)
    name = Path(message.file.name).name
    is_image = name.lower().endswith((".jpg", ".jpeg", ".png"))
    return FileResponse(message.file.open("rb"), as_attachment=not is_image, filename=name)
