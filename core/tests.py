from django.core.exceptions import ValidationError
from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse

from .forms import ProfileEditForm
from .models import ConnectionRequest, Profile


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


class AccountSignupTests(TestCase):
    def test_signup_creates_user_and_profile_and_logs_user_in(self):
        response = self.client.post(
            reverse("core:signup"),
            {
                "username": "newstudent",
                "email": "newstudent@example.com",
                "password1": "a-strong-password-8462",
                "password2": "a-strong-password-8462",
            },
        )

        self.assertRedirects(response, reverse("core:user_profile"))
        user = get_user_model().objects.get(username="newstudent")
        self.assertTrue(user.check_password("a-strong-password-8462"))
        profile = Profile.objects.get(user=user)
        self.assertEqual(profile.username, user.username)
        self.assertEqual(profile.email, user.email)
        self.assertEqual(profile.name, user.username)
        self.assertNotIn("password", [field.name for field in Profile._meta.fields])

    def test_signup_rejects_an_email_already_in_use(self):
        get_user_model().objects.create_user(
            username="existing",
            email="same@example.com",
            password="test-password",
        )

        response = self.client.post(
            reverse("core:signup"),
            {
                "username": "another",
                "email": "SAME@example.com",
                "password1": "a-strong-password-8462",
                "password2": "a-strong-password-8462",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "An account with this email already exists.")
        self.assertFalse(get_user_model().objects.filter(username="another").exists())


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

    def test_form_does_not_include_role(self):
        form = ProfileEditForm()

        self.assertEqual(
            list(form.fields),
            ["name", "profile_pic", "bio"],
        )
        self.assertNotIn("role", form.fields)

    def test_non_staff_cannot_access_edit_profile(self):
        self.client.force_login(self.user)

        response = self.client.get(reverse("core:edit_profile"))

        self.assertEqual(response.status_code, 302)
        self.assertNotContains(
            self.client.get(reverse("core:user_profile")),
            reverse("core:edit_profile"),
        )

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
