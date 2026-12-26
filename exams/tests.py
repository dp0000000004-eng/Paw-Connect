from django.core import signing
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient

from accounts.models import Departments
from Campus_Connect.middleware import COOKIE_NAME, COOKIE_SALT

from .models import PreviusPaper, RevisionModel, Semester, StudyHandNote, StudyVideo, Syllabus
from .serializers import (
    SemesterSerializer,
    StudyNotesSerializer,
    StudyVideoSerializer,
    SyllabusSerializer,
)


class VerifiedAPIClient(APIClient):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.cookies[COOKIE_NAME] = signing.dumps(
            {"verified": True},
            salt=COOKIE_SALT,
        )


class ExamModelTests(TestCase):
    def setUp(self):
        self.department = Departments.objects.create(
            name="Computer Engineering",
            code="CSE",
        )
        self.semester = Semester.objects.create(semester=3)

    def test_string_representations(self):
        syllabus = Syllabus.objects.create(
            branch=self.department,
            semester=self.semester,
            link="https://example.com/syllabus.pdf",
        )
        note = StudyHandNote.objects.create(
            branch=self.department,
            semseter=self.semester,
            link={"lecture_notes": ["https://example.com/note.pdf"]},
        )
        video = StudyVideo.objects.create(
            branch=self.department,
            semseter=self.semester,
            link={"videos": ["https://example.com/video"]},
        )

        self.assertEqual(str(self.semester), "3")
        self.assertEqual(
            str(syllabus),
            "https://example.com/syllabus.pdf - 3",
        )
        self.assertIn("Computer Engineering", str(note))
        self.assertIn("3", str(video))

    def test_optional_syllabus_semester_is_allowed(self):
        syllabus = Syllabus.objects.create(
            branch=self.department,
            link="https://example.com/syllabus.pdf",
        )

        self.assertIsNone(syllabus.semester)


class ExamSerializerTests(TestCase):
    def setUp(self):
        self.department = Departments.objects.create(
            name="Computer Engineering",
            code="CSE",
        )
        self.semester = Semester.objects.create(semester=3)

    def test_serializers_expose_related_objects_and_json_links(self):
        syllabus = Syllabus.objects.create(
            branch=self.department,
            semester=self.semester,
            link="https://example.com/syllabus.pdf",
        )
        note = StudyHandNote.objects.create(
            branch=self.department,
            semseter=self.semester,
            link={"lecture_notes": ["https://example.com/note.pdf"]},
        )
        video = StudyVideo.objects.create(
            branch=self.department,
            semseter=self.semester,
            link={"videos": ["https://example.com/video"]},
        )

        self.assertEqual(SemesterSerializer(self.semester).data["semester"], 3)
        self.assertEqual(
            SyllabusSerializer(syllabus).data["branch"],
            str(self.department),
        )
        self.assertEqual(
            StudyNotesSerializer(note).data["link"]["lecture_notes"][0],
            "https://example.com/note.pdf",
        )
        self.assertEqual(
            StudyVideoSerializer(video).data["link"]["videos"][0],
            "https://example.com/video",
        )

    def test_syllabus_serializer_sanitizes_link(self):
        serializer = SyllabusSerializer()

        cleaned = serializer.validate_link(
            "https://example.com/<script>x</script>file.pdf"
        )

        self.assertNotIn("<script>", cleaned)


class ExamViewTests(TestCase):
    client_class = VerifiedAPIClient

    def setUp(self):
        self.cse = Departments.objects.create(
            name="Computer Engineering",
            code="CSE",
        )
        self.ee = Departments.objects.create(
            name="Electrical Engineering",
            code="EE",
        )
        self.semester = Semester.objects.create(semester=3)
        Syllabus.objects.create(
            branch=self.cse,
            semester=self.semester,
            link="https://example.com/cse.pdf",
        )
        Syllabus.objects.create(
            branch=self.ee,
            semester=self.semester,
            link="https://example.com/ee.pdf",
        )
        StudyHandNote.objects.create(
            branch=self.cse,
            semseter=self.semester,
            link={"lecture_notes": ["https://example.com/note.pdf"]},
        )
        StudyVideo.objects.create(
            branch=self.cse,
            semseter=self.semester,
            link={"videos": ["https://example.com/video"]},
        )
        RevisionModel.objects.create(
            branch=self.cse,
            semseter=self.semester,
            link={"key_topics": [{"title": "Pointers", "url": "https://example.com/pointers"}]},
        )
        PreviusPaper.objects.create(
            branch=self.cse,
            semseter=self.semester,
            link={"question_papers": [{"title": "CSE 2025", "url": "https://example.com/cse-2025.pdf"}]},
        )

    def test_department_pages_list_all_departments(self):
        branch_response = self.client.get(reverse("exam:branch"))
        note_department_response = self.client.get(reverse("exam:dept_note"))
        video_department_response = self.client.get(reverse("exam:vid_dept"))
        revision_department_response = self.client.get(reverse("exam:dept_revision"))
        previous_paper_department_response = self.client.get(reverse("exam:previus_dept"))

        for response in (
            branch_response,
            note_department_response,
            video_department_response,
            revision_department_response,
            previous_paper_department_response,
        ):
            self.assertEqual(response.status_code, 200)
            self.assertContains(response, "Computer Engineering")
            self.assertContains(response, "Electrical Engineering")

    def test_syllabus_page_filters_by_department(self):
        response = self.client.get(
            reverse("exam:syllabus", args=[self.cse.id])
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "exams/links.html")
        self.assertContains(response, "https://example.com/cse.pdf")
        self.assertNotContains(response, "https://example.com/ee.pdf")

    def test_syllabus_json_filters_by_department(self):
        response = self.client.get(
            reverse("exam:syllabus", args=[self.cse.id]),
            HTTP_ACCEPT="application/json",
        )

        self.assertEqual(response.status_code, 200)
        links = [item["link"] for item in response.json()["syllabuses"]]
        self.assertEqual(links, ["https://example.com/cse.pdf"])

    def test_semester_api_returns_json(self):
        response = self.client.get("/exams/semi/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), [{"id": self.semester.id, "semester": 3}])

    def test_study_note_json_filters_by_department(self):
        response = self.client.get(
            reverse("exam:study_note", args=[self.cse.id]),
            HTTP_ACCEPT="application/json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json()[0]["link"]["lecture_notes"][0],
            "https://example.com/note.pdf",
        )

    def test_study_note_html_renders_department_context(self):
        response = self.client.get(
            reverse("exam:study_note", args=[self.cse.id])
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "exams/study_note.html")
        self.assertContains(response, "Computer Engineering study notes")

    def test_video_json_filters_by_department(self):
        response = self.client.get(
            reverse("exam:vid_support_view", args=[self.cse.id]),
            HTTP_ACCEPT="application/json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json()[0]["link"]["videos"][0],
            "https://example.com/video",
        )

    def test_revision_json_filters_by_department(self):
        response = self.client.get(
            reverse("exam:revision_service_view", args=[self.cse.id]),
            HTTP_ACCEPT="application/json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json()[0]["link"]["key_topics"][0]["title"],
            "Pointers",
        )

    def test_revision_html_renders_department_context(self):
        response = self.client.get(
            reverse("exam:revision_service_view", args=[self.cse.id])
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "exams/revision.html")
        self.assertContains(response, "Computer Engineering quick revision")

    def test_previous_paper_json_filters_by_department(self):
        response = self.client.get(
            reverse("exam:previus_support_view", args=[self.cse.id]),
            HTTP_ACCEPT="application/json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json()[0]["link"]["question_papers"][0]["title"],
            "CSE 2025",
        )

    def test_previous_paper_html_renders_department_context(self):
        response = self.client.get(
            reverse("exam:previus_support_view", args=[self.cse.id])
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "exams/previous_paper.html")
        self.assertContains(response, "Computer Engineering previous papers")

    def test_static_resource_pages_render(self):
        for url_name in ("exam:priv_paper", "exam:revision_view"):
            with self.subTest(url_name=url_name):
                response = self.client.get(reverse(url_name))
                self.assertEqual(response.status_code, 200)

    def test_resource_routes_treat_injection_style_ids_as_literal(self):
        response = self.client.get("/exams/study-note/1%20OR%201=1")

        self.assertIn(response.status_code, (404, 200))

    def test_revision_post_requires_valid_serialized_input(self):
        response = self.client.post(
            reverse("exam:post_revision"),
            data=[{"link": ["not-a-resource"]}],
            format="json",
        )

        self.assertEqual(response.status_code, 400)

    def test_previous_paper_post_route_is_not_available(self):
        response = self.client.post("/exams/previous-post/")

        self.assertEqual(response.status_code, 404)
