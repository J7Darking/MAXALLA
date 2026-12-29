from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .models import Conversation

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
    if request.method == "POST":
        text = request.POST.get("text", "").strip()[:4000]
        if text:
            conversation.messages.create(sender=request.user, text=text)
            conversation.save()
        return redirect("chat", user_id=other.pk)
    return render(request, "messenger/chat.html", {
        "people": sidebar(request.user),
        "other": other,
        "chat_messages": conversation.messages.all(),
    })
