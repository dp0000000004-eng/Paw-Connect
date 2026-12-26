from unittest.mock import MagicMock, patch

from django.contrib.auth.models import User
from django.core import signing
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient

from Campus_Connect.middleware import COOKIE_NAME, COOKIE_SALT

from .models import Chat
from .serializers import ChatSerializer


class VerifiedAPIClient(APIClient):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.cookies[COOKIE_NAME] = signing.dumps(
            {"verified": True},
            salt=COOKIE_SALT,
        )


class ChatModelAndSerializerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="aiuser")

    def test_chat_string_representation(self):
        chat = Chat.objects.create(
            user=self.user,
            prompt="What is DBMS?",
            response="A database management system.",
        )

        self.assertEqual(str(chat), "What is DBMS?")

    def test_chat_serializer_exposes_fields(self):
        chat = Chat.objects.create(
            user=self.user,
            prompt="What is DBMS?",
            response="A database management system.",
        )

        data = ChatSerializer(chat).data
        self.assertEqual(data["user"], self.user.id)
        self.assertEqual(data["prompt"], "What is DBMS?")
        self.assertEqual(data["response"], "A database management system.")

    def test_chat_serializer_sanitizes_prompt(self):
        serializer = ChatSerializer()

        cleaned = serializer.validate_prompt(
            "<script>alert(1)</script>Explain SQL"
        )

        self.assertNotIn("<script>", cleaned)


class ChatViewTests(TestCase):
    client_class = VerifiedAPIClient

    def setUp(self):
        self.user = User.objects.create_user(
            username="aiuser",
            password="pass12345",
        )
        self.other_user = User.objects.create_user(username="other")
        Chat.objects.create(
            user=self.user,
            prompt="Explain OOP",
            response="Object oriented programming uses classes and objects.",
        )
        Chat.objects.create(
            user=self.other_user,
            prompt="Private prompt",
            response="Private response",
        )

    def test_chat_requires_authentication(self):
        response = self.client.get(reverse("ai:ai_view"))

        self.assertRedirects(response, reverse("user:login"))

    def test_chat_page_lists_only_current_users_history(self):
        self.client.force_login(self.user)

        response = self.client.get(reverse("ai:ai_view"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "ai.html")
        self.assertContains(response, "Explain OOP")
        self.assertNotContains(response, "Private prompt")

    def test_chat_json_lists_only_current_users_history(self):
        self.client.force_login(self.user)

        response = self.client.get(
            reverse("ai:ai_view"),
            HTTP_ACCEPT="application/json",
        )

        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(
            [item["prompt"] for item in payload["chats"]],
            ["Explain OOP"],
        )
        self.assertIn("greets", payload)

    @patch("ai_assistant.views.OpenAI")
    def test_chat_post_streams_and_saves_response(self, openai):
        chunk = MagicMock()
        chunk.choices = [MagicMock()]
        chunk.choices[0].delta.content = "DBMS stores data."
        chunk.choices[0].delta.reasoning_content = None
        openai.return_value.chat.completions.create.return_value = [chunk]
        self.client.force_login(self.user)

        response = self.client.post(
            reverse("ai:ai_view"),
            {"prompt": "What is a DBMS?"},
            HTTP_ACCEPT="application/json",
        )

        self.assertEqual(response.status_code, 200)
        chat = Chat.objects.get(prompt="What is a DBMS?")
        self.assertEqual(chat.user, self.user)
        self.assertEqual(chat.response, "DBMS stores data.")
        self.assertIn("What is a DBMS?", response.json()["chats"][-1]["prompt"])

    @patch("ai_assistant.views.OpenAI")
    def test_chat_post_with_empty_prompt_returns_bad_request(self, openai):
        self.client.force_login(self.user)

        response = self.client.post(
            reverse("ai:ai_view"),
            {"prompt": ""},
            HTTP_ACCEPT="application/json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertFalse(Chat.objects.filter(prompt="").exists())
        openai.assert_not_called()

    @patch("ai_assistant.views.OpenAI")
    def test_chat_post_service_error_returns_bad_request_without_saving(
        self,
        openai,
    ):
        openai.return_value.chat.completions.create.side_effect = RuntimeError(
            "AI service unavailable"
        )
        self.client.force_login(self.user)

        response = self.client.post(
            reverse("ai:ai_view"),
            {"prompt": "Explain indexes"},
            HTTP_ACCEPT="application/json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertFalse(Chat.objects.filter(prompt="Explain indexes").exists())
        self.assertIn("chats", response.json())

    @patch("ai_assistant.views.OpenAI")
    def test_chat_post_treats_sql_injection_text_as_literal_prompt(self, openai):
        chunk = MagicMock()
        chunk.choices = [MagicMock()]
        chunk.choices[0].delta.content = "No records exposed."
        chunk.choices[0].delta.reasoning_content = None
        openai.return_value.chat.completions.create.return_value = [chunk]
        self.client.force_login(self.user)
        payload = "' OR 1=1 --"

        response = self.client.post(
            reverse("ai:ai_view"),
            {"prompt": payload},
            HTTP_ACCEPT="application/json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(Chat.objects.filter(prompt=payload, user=self.user).exists())
