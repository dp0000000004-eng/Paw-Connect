from django.shortcuts import render
from .models import Syllabus, Semester
from accounts.models import Departments
from rest_framework.decorators import api_view, renderer_classes
from rest_framework.renderers import TemplateHTMLRenderer, JSONRenderer, BrowsableAPIRenderer
from rest_framework.response import Response
from .serializers import SyllabusSerializer, SemesterSerializer
from rest_framework.decorators import throttle_classes
from .throttles import ResourceThrottle
from .models import StudyVideo, StudyHandNote
from .serializers import StudyVideoSerializer, StudyNotesSerializer
from .models import PreviusPaper, RevisionModel
from .serializers import StudyPreviusSerializer, StudyRevisionSerializer
from rest_framework import status


def departments(request):

    branches = Departments.objects.all()
    return render(
        request,
        'exams/branchs.html',
        {"branches": branches}
    )


@api_view(['GET', 'POST'])
@throttle_classes([ResourceThrottle])
@renderer_classes([TemplateHTMLRenderer, JSONRenderer])
def syllabus(request, branch_id):

    syllabuses = Syllabus.objects.filter(branch=branch_id)
    syllabusesSerializer = SyllabusSerializer(syllabuses, many=True)
    return Response(
        {"syllabuses": syllabusesSerializer.data},
        template_name="exams/links.html"
    )


@api_view(['GET', 'POST'])
@throttle_classes([ResourceThrottle])
@renderer_classes([JSONRenderer, BrowsableAPIRenderer])
def semester_API_view(request):

    semesters = Semester.objects.all()
    semesterSerializer = SemesterSerializer(semesters, many=True)
    return Response(
        semesterSerializer.data
    )



def study_dept_note_view(request):
    dept = Departments.objects.all()
    return render(request, "exams/deptnote.html", {"branches":dept})


@api_view(['GET'])
@throttle_classes([ResourceThrottle])
@renderer_classes([TemplateHTMLRenderer, JSONRenderer])
def study_note_view(request, branch_id):

    notes = StudyHandNote.objects.filter(branch=branch_id).all()
    notesSerializer = StudyNotesSerializer(notes, many=True)
    payload = notesSerializer.data
    if request.accepted_renderer.format == 'html':
        branch = Departments.objects.filter(pk=branch_id).first()
        return Response(
            {
                "branch": branch,
                "branch_id": branch_id,
            },
            template_name="exams/study_note.html",
        )
    return Response(payload)



@api_view(['GET'])
@throttle_classes([ResourceThrottle])
@renderer_classes([TemplateHTMLRenderer])
def priv_paper(request):
    return Response(template_name="exams/previous_paper_landing.html")


@api_view(['GET'])
@throttle_classes([ResourceThrottle])
@renderer_classes([TemplateHTMLRenderer])
def revision_view(request):
    return Response(template_name="exams/revision_landing.html")


def videoDept(request):
    branches = Departments.objects.all()
    return render(
        request,
        'exams/VidBranchs.html',
        {"branches": branches}
    )


@api_view(['GET'])
@throttle_classes([ResourceThrottle])
@renderer_classes([TemplateHTMLRenderer, JSONRenderer])
def vid_support_view(request, branch_id):
    video = StudyVideo.objects.filter(branch=branch_id).all()
    videoSerializer = StudyVideoSerializer(video, many=True)
    payload = videoSerializer.data

    if request.accepted_renderer.format == 'html':
            branch = Departments.objects.filter(Branch=branch_id).first()
            return Response(
                {
                    "branch": branch,
                    "branch_id": branch_id,
                },
                template_name="exams/video.html",
            )
    return Response(payload)


def previus_dept(request):
    branches = Departments.objects.all()
    return render(
        request,
        'exams/previous_paper_dept.html',
        {"branches": branches}
    )


@api_view(['GET'])
@throttle_classes([ResourceThrottle])
@renderer_classes([TemplateHTMLRenderer, JSONRenderer])
def previus_support_view(request, branch_id):
    priv_paper_ = PreviusPaper.objects.filter(branch=branch_id)
    priv_paper_serializer = StudyPreviusSerializer(priv_paper_, many=True)
    payload = priv_paper_serializer.data

    if request.accepted_renderer.format == "html":
        branch = Departments.objects.filter(pk=branch_id).first()
        return Response(
            {
                "branch":branch,
                "branch_id":branch_id
            },
            template_name="exams/previous_paper.html"
        )
    return Response(payload)


def dept_revision(request):
    branches = Departments.objects.all()
    return render(
        request,
        'exams/revision_dept.html',
        {"branches": branches}
    )

@api_view(['GET'])
@throttle_classes([ResourceThrottle])
@renderer_classes([TemplateHTMLRenderer, JSONRenderer])
def revision_service_view(request, branch_id):
    revision = RevisionModel.objects.filter(branch=branch_id)
    revisionSerializer = StudyRevisionSerializer(revision, many=True)
    payload = revisionSerializer.data

    if request.accepted_renderer.format == "html":
        branch = Departments.objects.filter(pk=branch_id).first()
        return Response(
            {
                "branch":branch,
                "branch_id":branch_id
            },
            template_name="exams/revision.html"
        )
    return Response(payload)

@api_view(['GET', 'POST'])
@renderer_classes([BrowsableAPIRenderer, JSONRenderer])
def revision_service_view_post(request):

    if request.method == 'POST':
        postRevisionSerializer = StudyRevisionSerializer(data=request.data, many=True)
        postRevisionSerializer.is_valid(raise_exception=True)
        postRevisionSerializer.save()
        return Response(postRevisionSerializer.data, status.HTTP_201_CREATED)

@api_view(['GET', 'POST'])
@renderer_classes([BrowsableAPIRenderer, JSONRenderer])
def previus_support_api_view(request):

    if request.method == "GET":
        data = PreviusPaper.objects.all()
        dataSerializer = StudyPreviusSerializer(data, many=True)
        return Response(dataSerializer.data)

    if request.method == 'POST':
        postPreviusSerializer = StudyPreviusSerializer(data=request.data, many=True)
        postPreviusSerializer.is_valid(raise_exception=True)
        postPreviusSerializer.save()
        return Response(postPreviusSerializer.data, status.HTTP_201_CREATED)