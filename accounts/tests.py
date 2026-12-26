from unittest.mock import patch

from django.contrib.auth.models import User
from django.core import signing
from django.core.cache import cache
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient

from Campus_Connect.middleware import COOKIE_NAME, COOKIE_SALT

from .forms import FeedbackForm, StudentForm
from .models import (
    Collage_Meta_Data,
    Contact,
    Departments,
    FeedBack,
    HOD_Model,
    Students,
)
from .serializers import (
    CollageMetaSerializer,
    ContactSerializer,
    DepartmentSerializer,
    FeedBackSerializer,
    HOD_ModelSerializer,
    StudentsSerializer,
)


class VerifiedAPIClient(APIClient):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.cookies[COOKIE_NAME] = signing.dumps(
            {"verified": True},
            salt=COOKIE_SALT,
        )


class AccountModelTests(TestCase):
    def setUp(self):
        self.department = Departments.objects.create(
            name="Computer Engineering",
            code="CSE",
        )

    def test_department_string_representation(self):
        self.assertEqual(
            str(self.department),
            f"Computer Engineering {self.department.id} CSE",
        )

    def test_student_string_representation(self):
        student = Students.objects.create(
            first_name="Rahul",
            last_name="Sahu",
            email="rahul@example.com",
            branch=self.department,
            register_no="REG001",
            phone_no=9876543210,
        )

        self.assertEqual(
            str(student),
            f"Rahul Sahu {self.department}",
        )

    def test_hod_string_representation(self):
        hod = HOD_Model.objects.create(
            name="Dr. Sharma",
            department=self.department,
            description="Head of CSE",
        )

        self.assertIn("Dr. Sharma", str(hod))
        self.assertIn("Computer Engineering", str(hod))

    def test_feedback_and_contact_string_representations(self):
        user = User.objects.create_user(username="student")
        feedback = FeedBack.objects.create(user=user, description="Great portal")
        contact = Contact.objects.create(
            email="office@college.edu",
            contact_no=1234567890,
        )

        self.assertEqual(str(feedback), "Great portal")
        self.assertEqual(
            str(contact),
            "Email - office@college.edu Contact - 1234567890",
        )

    def test_college_metadata_can_be_created_without_start_year(self):
        college = Collage_Meta_Data.objects.create(name="GP Angul")

        self.assertIsNone(college.start_in)


class AccountFormTests(TestCase):
    def setUp(self):
        self.department = Departments.objects.create(name="IoT", code="IOT")

    def test_student_form_accepts_valid_student(self):
        form = StudentForm(
            data={
                "first_name": "Asha",
                "last_name": "Das",
                "email": "asha@example.com",
                "branch": self.department.id,
                "register_no": "REG002",
                "phone_no": 9998887776,
            }
        )

        self.assertTrue(form.is_valid(), form.errors)

    def test_student_form_requires_all_model_fields(self):
        form = StudentForm(data={"first_name": "Asha"})

        self.assertFalse(form.is_valid())
        self.assertIn("last_name", form.errors)
        self.assertIn("branch", form.errors)

    def test_feedback_form_requires_description(self):
        self.assertFalse(FeedbackForm(data={"description": ""}).is_valid())
        self.assertTrue(
            FeedbackForm(data={"description": "Add attendance"}).is_valid()
        )


class AccountSerializerTests(TestCase):
    def setUp(self):
        self.department = Departments.objects.create(
            name="Computer Engineering",
            code="CSE",
        )
        self.user = User.objects.create_user(username="serialuser")

    def test_serializers_expose_model_fields(self):
        college = Collage_Meta_Data.objects.create(name="GP Angul", start_in=1957)
        hod = HOD_Model.objects.create(
            name="Dr. Sharma",
            department=self.department,
            description="Head of CSE",
        )
        student = Students.objects.create(
            first_name="Rahul",
            last_name="Sahu",
            email="rahul@example.com",
            branch=self.department,
            register_no="REG001",
            phone_no=9876543210,
        )
        contact = Contact.objects.create(
            email="office@college.edu",
            contact_no=1234567890,
        )
        feedback = FeedBack.objects.create(
            user=self.user,
            description="Great portal",
        )

        self.assertEqual(CollageMetaSerializer(college).data["start_in"], 1957)
        self.assertEqual(
            DepartmentSerializer(self.department).data["code"],
            "CSE",
        )
        self.assertEqual(HOD_ModelSerializer(hod).data["department"], str(self.department))
        self.assertEqual(StudentsSerializer(student).data["branch"], self.department.id)
        self.assertEqual(ContactSerializer(contact).data["contact_no"], 1234567890)
        self.assertEqual(FeedBackSerializer(feedback).data["user"], "serialuser")

    def test_department_serializer_sanitizes_script_content(self):
        serializer = DepartmentSerializer(
            data={"name": "<script>alert(1)</script>IoT", "code": "IOT"}
        )

        self.assertTrue(serializer.is_valid(), serializer.errors)
        self.assertNotIn("<script>", serializer.validated_data["name"])


class AccountViewTests(TestCase):
    client_class = VerifiedAPIClient

    def setUp(self):
        cache.clear()
        self.user = User.objects.create_user(
            username="tester",
            email="tester@example.com",
            password="secret123",
        )
        self.department = Departments.objects.create(name="CSE", code="CSE")
        HOD_Model.objects.create(
            name="HOD One",
            department=self.department,
            description="Department head",
        )
        Contact.objects.create(
            email="help@college.edu",
            contact_no=1112223334,
        )

    def test_public_pages_render_expected_templates(self):
        for url_name, template_name in (
            ("user:home", "welcome.html"),
            ("user:login", "Login.html"),
            ("user:create_account", "create_acc.html"),
            ("user:about", "about.html"),
            ("user:feedback", "feedback.html"),
            ("user:contact", "contact.html"),
        ):
            with self.subTest(url_name=url_name):
                response = self.client.get(reverse(url_name))
                self.assertEqual(response.status_code, 200)
                self.assertTemplateUsed(response, template_name)

    def test_root_url_renders_home(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "welcome.html")

    def test_login_success_sets_session_and_redirects_home(self):
        response = self.client.post(
            reverse("user:login"),
            {"username": "tester", "password": "secret123"},
        )

        self.assertRedirects(response, reverse("user:home"))
        self.assertEqual(
            int(self.client.session["_auth_user_id"]),
            self.user.id,
        )

    def test_login_failure_shows_error(self):
        response = self.client.post(
            reverse("user:login"),
            {"username": "tester", "password": "wrong"},
        )

        self.assertRedirects(response, reverse("user:login"), fetch_redirect_response=False)
        follow_response = self.client.get(reverse("user:login"))
        self.assertContains(follow_response, "Invalid Credentials")

    def test_banned_user_cannot_login(self):
        self.user.profile.banned = True
        self.user.profile.save(update_fields=("banned",))

        response = self.client.post(
            reverse("user:login"),
            {"username": "tester", "password": "secret123"},
        )

        self.assertRedirects(response, reverse("user:login"), fetch_redirect_response=False)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_login_treats_injection_payload_as_literal_credentials(self):
        response = self.client.post(
            reverse("user:login"),
            {"username": "' OR 1=1 --", "password": "' OR 1=1 --"},
        )

        self.assertRedirects(response, reverse("user:login"), fetch_redirect_response=False)
        self.assertNotIn("_auth_user_id", self.client.session)

    @patch("accounts.views.send_welcome_email")
    def test_create_account_rejects_missing_required_fields(self, send_welcome_email):
        before = User.objects.count()

        response = self.client.post(reverse("user:create_account"), {})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Username, email, and password are required.")
        self.assertEqual(User.objects.count(), before)
        send_welcome_email.assert_not_called()

    def test_feedback_rejects_empty_or_overlong_description(self):
        self.client.force_login(self.user)

        empty_response = self.client.post(
            reverse("user:feedback"),
            {"description": "   "},
        )
        long_response = self.client.post(
            reverse("user:feedback"),
            {"description": "x" * 1001},
        )

        self.assertEqual(empty_response.status_code, 400)
        self.assertEqual(long_response.status_code, 400)
        self.assertFalse(FeedBack.objects.filter(description="   ").exists())

    def test_logout_requires_login_and_clears_session(self):
        protected_response = self.client.get(reverse("user:logout"))
        self.assertEqual(protected_response.status_code, 302)
        self.assertEqual(
            protected_response.url,
            "/accounts/login/?next=/user/logout/",
        )

        self.client.force_login(self.user)
        response = self.client.get(reverse("user:logout"))
        self.assertRedirects(response, reverse("user:home"))
        self.assertNotIn("_auth_user_id", self.client.session)

    @patch("accounts.views.send_welcome_email")
    def test_create_account_hashes_password_and_logs_in(self, send_welcome_email):
        response = self.client.post(
            reverse("user:create_account"),
            {
                "username": "newuser",
                "email": "new@example.com",
                "password": "newpass123",
            },
        )

        user = User.objects.get(username="newuser")
        self.assertRedirects(response, reverse("user:home"))
        self.assertNotEqual(user.password, "newpass123")
        self.assertTrue(user.check_password("newpass123"))
        send_welcome_email.assert_called_once_with("newuser", "new@example.com")
        self.assertEqual(int(self.client.session["_auth_user_id"]), user.id)

    @patch("accounts.views.send_welcome_email")
    def test_duplicate_username_does_not_create_another_user(self, send_welcome_email):
        before = User.objects.count()

        response = self.client.post(
            reverse("user:create_account"),
            {
                "username": "tester",
                "email": "dup@example.com",
                "password": "anotherpass",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Username exists")
        self.assertEqual(User.objects.count(), before)

    def test_feedback_page_lists_feedback_and_authenticated_user_can_post(self):
        feedback = FeedBack.objects.create(
            user=self.user,
            description="Existing feedback",
        )

        response = self.client.get(reverse("user:feedback"))
        self.assertContains(response, feedback.description)

        self.client.force_login(self.user)
        response = self.client.post(
            reverse("user:feedback"),
            {"description": "Need more exam links"},
        )
        self.assertRedirects(response, reverse("user:home"))
        created = FeedBack.objects.get(description="Need more exam links")
        self.assertEqual(created.user, self.user)

    def test_feedback_post_without_login_does_not_create_feedback(self):
        response = self.client.post(
            reverse("user:feedback"),
            {"description": "Anonymous feedback"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(
            FeedBack.objects.filter(description="Anonymous feedback").exists()
        )

    def test_about_and_contact_render_database_content(self):
        about_response = self.client.get(reverse("user:about"))
        contact_response = self.client.get(reverse("user:contact"))

        self.assertContains(about_response, "HOD One")
        self.assertContains(contact_response, "help@college.edu")

    def test_contact_redirects_home_when_no_contact_exists(self):
        Contact.objects.all().delete()

        response = self.client.get(reverse("user:contact"))

        self.assertRedirects(response, reverse("user:home"))

    def test_api_content_negotiation_returns_serialized_payloads(self):
        FeedBack.objects.create(user=self.user, description="API feedback")

        about_response = self.client.get(
            reverse("user:about"),
            HTTP_ACCEPT="application/json",
        )
        feedback_response = self.client.get(
            reverse("user:feedback"),
            HTTP_ACCEPT="application/json",
        )
        contact_response = self.client.get(
            reverse("user:contact"),
            HTTP_ACCEPT="application/json",
        )

        self.assertEqual(about_response.json()["hods"][0]["name"], "HOD One")
        self.assertEqual(
            feedback_response.json()["feedbacks"][0]["description"],
            "API feedback",
        )
        self.assertEqual(
            contact_response.json()["datas"]["email"],
            "help@college.edu",
        )
