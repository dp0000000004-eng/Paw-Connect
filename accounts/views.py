from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.db import IntegrityError, transaction
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from .models import HOD_Model, FeedBack
import os
import logging
import requests
from dotenv import load_dotenv
from .serializers import HOD_ModelSerializer
from rest_framework.response import Response
from .models import Contact
from rest_framework.decorators import api_view, renderer_classes
from rest_framework.renderers import TemplateHTMLRenderer, JSONRenderer
from .serializers import FeedBackSerializer, ContactSerializer
from .throttles import ConttactTrottle, FeedBackTrottle
from rest_framework.decorators import throttle_classes
from core.models import Profile



# ---------------------------------------------------------------------------
# HOME
# Shows the welcome / landing page (welcome.html)
# ---------------------------------------------------------------------------

def home(request):
    return render(request, 'welcome.html')


def createAccount(request):

    try:
        with transaction.atomic():
            
            if request.method == "POST":

                username = (request.POST.get('username') or "").strip()
                email = (request.POST.get('email') or "").strip()
                raw_password = request.POST.get('password') or ""

                if not username or not email or not raw_password:
                    messages.error(request, "Username, email, and password are required.")
                    return render(request, 'create_acc.html')
                try:
                    validate_email(email)
                except ValidationError:
                    messages.error(request, "Enter a valid email address.")
                    return render(request, 'create_acc.html')

                user = User(
                    username=username,
                    email=email
                )

                user.set_password(raw_password)

                send_welcome_email(username, email)

                user.save()

                username = ""
                email = ""
                raw_password = ""

                login(request, user)
                return redirect('user:home')

    except IntegrityError:
        messages.error(request, "Username exists in this name try another :( ")

    return render(
        request,
        'create_acc.html'
    )


logger = logging.getLogger(__name__)

def send_welcome_email(username, email):
    load_dotenv()
    try:
        response = requests.post(
            "https://api.brevo.com/v3/smtp/email",
            headers={
                "api-key": os.environ.get('BREVO_API_KEY'),
                "Content-Type": "application/json",
            },
            json={
                "sender": {"name": "PawBytes Team", "email": os.environ.get('EMAIL_HOST_USER')},
                "to": [{"email": email, "name": username}],
                "subject": "Your PawConnect account is ready",
                "textContent": f"""
                            Hi {username},
            
                    Welcome to PawConnect — your college portal for attendance, notices, 
                    exam results, and your AI study assistant, Paw AI.
            
                    Your account has been created successfully. Here's what you can do next:
            
                    - Practice with Paw AI before your next exam
                    - View the latest notices
                    - Can Know Closely about our collage
            
            
                    Thanks,
                    The PawBytes Team
            
                    ---
                    PawConnect | Govt. Polytechnic Angul, Odisha
                            """,
            },
            timeout=5,  
        )
        response.raise_for_status()
    except Exception as e:
        logger.error(f"Failed to send welcome email: {type(e).__name__} : {e}")


def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            username=username,
            password=password
        )
        if user:
            profile = Profile.objects.get(user=user)
        else:  messages.error(request,"Invalid Credentials! "); return redirect("user:login")
        if profile.banned:
            messages.error(request, message="Your account has been banned :(")
            return redirect("user:login")

        if user is not None:
            login(
                request,
                user
            )

            return redirect('user:home')

        else:
            messages.error(
                request,
                "Invalid Credentials! "
            )

    return render(
        request,
        'Login.html'
    )



@api_view(['GET', "POST"])
@renderer_classes([TemplateHTMLRenderer, JSONRenderer])
def about_view(request):

    hods = HOD_Model.objects.all()
    hods_serializer = HOD_ModelSerializer(hods, many=True)

    return Response(
        {
            "hods": hods_serializer.data
        },
        template_name='about.html'
    )


@api_view(['GET', 'POST'])
@throttle_classes([FeedBackTrottle])
@renderer_classes([TemplateHTMLRenderer, JSONRenderer])
def feedback(request):

    if request.user.is_authenticated:

        if request.method == "POST":

            user = User.objects.get(
                username=request.user
            )
            username = user

            description = request.POST.get('description')
            if not isinstance(description, str) or not description.strip():
                messages.error(request, "Feedback description is required.")
                feedbacks = FeedBack.objects.all()
                return Response(
                    {"feedbacks": FeedBackSerializer(feedbacks, many=True).data},
                    template_name="feedback.html",
                    status=400,
                )
            description = description.strip()
            if len(description) > 1000:
                messages.error(request, "Feedback description is too long.")
                feedbacks = FeedBack.objects.all()
                return Response(
                    {"feedbacks": FeedBackSerializer(feedbacks, many=True).data},
                    template_name="feedback.html",
                    status=400,
                )

            feedback = FeedBack(
                user=username,
                description=description
            )

            feedback.save()

            referer = request.META.get("HTTP_REFERER")
            if referer and url_has_allowed_host_and_scheme(
                referer,
                allowed_hosts={request.get_host()},
                require_https=request.is_secure(),
            ):
                return redirect(referer)
            return redirect(reverse("user:home"))

    feedbacks = FeedBack.objects.all()
    feedbacksSerializer = FeedBackSerializer(feedbacks, many=True)

    return Response(
        {
            'feedbacks':feedbacksSerializer.data
        },
        template_name="feedback.html"
    )


@login_required
def logout_view(request):
    logout(request)
    return redirect(request.META.get("HTTP_REFERER") or 'user:home')


@api_view(['GET', 'POST'])
@throttle_classes([ConttactTrottle])
@renderer_classes([TemplateHTMLRenderer, JSONRenderer])
def contact_view(request):

    contacts = Contact.objects.all()
    contactsSerializer = ContactSerializer(contacts, many=True)


    try:
    
        return Response(
            {
                'datas': contactsSerializer.data[0]
            },
            template_name="contact.html"
        )
    
    except IndexError:
        return redirect(request.META.get("HTTP_REFERER") or 'user:home')
