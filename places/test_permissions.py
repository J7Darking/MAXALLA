import tempfile
from unittest import mock

from django.contrib.auth import get_user_model
from django.core.files.base import ContentFile
from django.core.files.storage import FileSystemStorage
from django.test import TestCase
from django.urls import reverse

from messenger.models import Conversation, Message
from places.models import Announcement, Appeal, Mahalla, Resident


class PermissionTests(TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        storage = FileSystemStorage(location=tmp.name)
        for model in (Message, Appeal, Announcement):
            patcher = mock.patch.object(model._meta.get_field("file"), "storage", storage)
            patcher.start()
            self.addCleanup(patcher.stop)

        first = Mahalla.objects.create(name="Birinchi")
        second = Mahalla.objects.create(name="Ikkinchi")
        self.author = self.make("author", first)
        self.friend = self.make("friend", first)
        self.neighbor = self.make("neighbor", first)
        self.vakil = self.make("vakil", first, True)
        self.other_vakil = self.make("other_vakil", second, True)

        chat = Conversation.between(self.author, self.friend)
        message = chat.messages.create(sender=self.author, file=ContentFile(b"x", name="a.pdf"))
        self.appeal = Appeal.objects.create(
            mahalla=first, author=self.author, title="t", text="t",
            file=ContentFile(b"x", name="b.pdf"))
        self.chat_url = reverse("chat_file", args=[message.pk])
        self.appeal_url = reverse("appeal_file", args=[self.appeal.pk])

    def make(self, username, mahalla, is_vakil=False):
        user = get_user_model().objects.create_user(username, password="Test-parol-123")
        Resident.objects.create(user=user, mahalla=mahalla, is_vakil=is_vakil)
        return user

    def status(self, user, url):
        self.client.force_login(user)
        response = self.client.get(url)
        if response.streaming:
            b"".join(response.streaming_content)
        return response.status_code

    def test_chat_file(self):
        self.assertEqual(self.status(self.author, self.chat_url), 200)
        self.assertEqual(self.status(self.friend, self.chat_url), 200)
        self.assertEqual(self.status(self.neighbor, self.chat_url), 404)
        self.assertEqual(self.status(self.vakil, self.chat_url), 404)

    def test_appeal_file(self):
        self.assertEqual(self.status(self.author, self.appeal_url), 200)
        self.assertEqual(self.status(self.vakil, self.appeal_url), 200)
        self.assertEqual(self.status(self.neighbor, self.appeal_url), 404)
        self.assertEqual(self.status(self.other_vakil, self.appeal_url), 404)

    def test_only_own_vakil_changes_status(self):
        data = {"appeal_id": self.appeal.pk, "status": "done", "reply": "ok"}
        for user in (self.author, self.neighbor, self.other_vakil):
            self.client.force_login(user)
            self.assertEqual(self.client.post(reverse("appeals"), data).status_code, 404)
        self.client.force_login(self.vakil)
        self.client.post(reverse("appeals"), data)
        self.appeal.refresh_from_db()
        self.assertEqual(self.appeal.status, "done")

    def test_anonymous_is_redirected(self):
        for url in (self.chat_url, self.appeal_url):
            self.assertEqual(self.client.get(url).status_code, 302)

    def test_announcement_file(self):
        item = Announcement.objects.create(
            mahalla=self.vakil.resident_set.first().mahalla if hasattr(self.vakil, "resident_set")
            else self.vakil.resident.mahalla,
            author=self.vakil, title="t", text="t", file=ContentFile(b"x", name="c.pdf"))
        url = reverse("announcement_file", args=[item.pk])
        self.assertEqual(self.status(self.neighbor, url), 200)
        self.assertEqual(self.status(self.other_vakil, url), 404)
