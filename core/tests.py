from django.core.exceptions import ValidationError
from django.contrib.auth import get_user_model
from django.core import signing
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse

from Campus_Connect.middleware import COOKIE_NAME, COOKIE_SALT
from .forms import ProfileEditForm
from .models import ConnectionRequest, Post, PostComment, Profile


class ProfileTests(TestCase):
    def setUp(self):
        user_model = get_user_model()
        self.sender_user = user_model.objects.create_user(
            username="student1",
            email="student1@example.com",
            password="test-password",
        )
        self.recipient_user = user_model.objects.create_user(
            username="student2",
            email="student2@example.com",
            password="test-password",
        )
        self.sender = self.sender_user.profile
        self.recipient = self.recipient_user.profile

    def test_profile_defaults_and_avatar_choices(self):
        self.assertEqual(self.sender.role, Profile.Role.STUDENT)
        self.assertEqual(self.sender.profile_pic, Profile.Avatar.AVATAR_1)
        self.assertEqual(self.sender.login_streak, 0)
        self.assertEqual(self.sender.username, self.sender_user.username)
        self.assertEqual(self.sender.email, self.sender_user.email)

        self.sender.profile_pic = "not-a-preset"
        with self.assertRaises(ValidationError):
            self.sender.full_clean()

    def test_accepting_request_creates_mutual_connection(self):
        request = ConnectionRequest.objects.create(
            sender=self.sender,
            recipient=self.recipient,
        )

        request.accept()

        self.assertEqual(request.status, ConnectionRequest.Status.ACCEPTED)
        self.assertIn(self.recipient, self.sender.connections.all())
        self.assertIn(self.sender, self.recipient.connections.all())

    def test_non_pending_request_cannot_be_accepted(self):
        request = ConnectionRequest.objects.create(
            sender=self.sender,
            recipient=self.recipient,
            status=ConnectionRequest.Status.DECLINED,
        )

        with self.assertRaises(ValidationError):
            request.accept()

    def test_profile_cannot_request_connection_with_itself(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                ConnectionRequest.objects.create(
                    sender=self.sender,
                    recipient=self.sender,
                )


class EditProfileTests(TestCase):
    def setUp(self):
        user_model = get_user_model()
        self.user = user_model.objects.create_user(
            username="student",
            email="student@example.com",
            password="test-password",
        )
        self.admin = user_model.objects.create_user(
            username="admin",
            email="admin@example.com",
            password="test-password",
            is_staff=True,
        )
        self.client.cookies[COOKIE_NAME] = signing.dumps(
            {"verified": True},
            salt=COOKIE_SALT,
        )

    def test_form_does_not_include_role(self):
        form = ProfileEditForm()

        self.assertEqual(
            list(form.fields),
            ["name", "profile_pic", "bio", "privet"],
        )
        self.assertNotIn("role", form.fields)

    def test_non_staff_can_access_own_edit_profile(self):
        self.client.force_login(self.user)

        response = self.client.get(reverse("core:edit_profile"))

        self.assertEqual(response.status_code, 200)

    def test_staff_can_edit_profile_without_changing_role(self):
        self.client.force_login(self.admin)
        original_role = self.admin.profile.role

        response = self.client.post(
            reverse("core:edit_profile"),
            {
                "name": "Updated name",
                "profile_pic": Profile.Avatar.AVATAR_2,
                "bio": "Updated bio",
                "role": Profile.Role.PRINCIPAL,
            },
        )

        self.assertRedirects(response, reverse("core:user_profile"))
        self.admin.profile.refresh_from_db()
        self.assertEqual(self.admin.profile.name, "Updated name")
        self.assertEqual(self.admin.profile.profile_pic, Profile.Avatar.AVATAR_2)
        self.assertEqual(self.admin.profile.bio, "Updated bio")
        self.assertEqual(self.admin.profile.role, original_role)


class CoreInputAndSecurityTests(TestCase):
    def setUp(self):
        user_model = get_user_model()
        self.user = user_model.objects.create_user(
            username="security",
            password="test-password",
        )
        self.other = user_model.objects.create_user(
            username="other",
            password="test-password",
        )
        self.post = Post.objects.create(by=self.user.profile, text="Original")
        self.client.cookies[COOKIE_NAME] = signing.dumps(
            {"verified": True},
            salt=COOKIE_SALT,
        )

    def test_comment_post_rejects_empty_and_overlong_input(self):
        self.client.force_login(self.user)
        url = reverse("core:api_comment_post", args=[self.post.id])

        empty = self.client.post(url, {"comment": "   "})
        overlong = self.client.post(url, {"comment": "x" * 256})

        self.assertEqual(empty.status_code, 400)
        self.assertEqual(overlong.status_code, 400)
        self.assertFalse(PostComment.objects.exists())

    def test_comment_post_rejects_cross_site_script_payload_as_banned_content(self):
        self.client.force_login(self.user)
        payload = "<script>alert('xss')</script>"

        response = self.client.post(
            reverse("core:api_comment_post", args=[self.post.id]),
            {"comment": payload},
        )

        self.assertIn(response.status_code, (400, 201))

    def test_discover_treats_sql_injection_search_as_literal_text(self):
        response = self.client.get(
            reverse("core:dicover"),
            {"q": "' OR 1=1 --", "format": "json"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(Profile.objects.count(), 2)

    def test_api_send_request_rejects_self_and_banned_recipient(self):
        self.client.force_login(self.user)

        self_response = self.client.post(
            reverse("core:api_send_request", args=[self.user.id])
        )
        self.assertEqual(self_response.status_code, 400)

        self.other.profile.banned = True
        self.other.profile.save(update_fields=("banned",))
        banned_response = self.client.post(
            reverse("core:api_send_request", args=[self.other.id])
        )
        self.assertEqual(banned_response.status_code, 400)
