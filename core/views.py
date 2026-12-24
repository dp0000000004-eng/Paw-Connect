from django.contrib.auth.decorators import login_required
from django.http import  HttpResponseForbidden, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.db import IntegrityError
from django.db.models import Q
from django.views.decorators.http import require_POST
from django.urls import reverse
from .forms import ProfileEditForm
from .models import Profile, ConnectionRequest
from django.core.paginator import Paginator, Page, EmptyPage
from .paginators import Paginators as Pagination
from django.contrib import messages
from .models import Post, PostComment
from rest_framework.response import Response
from rest_framework.decorators import api_view, renderer_classes
from rest_framework.renderers import JSONRenderer, TemplateHTMLRenderer
from rest_framework.decorators import throttle_classes
from .throttle import ProfileThrottle, ConnectionThrottle
from django.contrib.auth import logout
from better_profanity import profanity




@api_view(['GET'])
@renderer_classes([TemplateHTMLRenderer, JSONRenderer])
@throttle_classes([ProfileThrottle])
@login_required
def user_profile(request):

    profile = get_object_or_404(Profile, user=request.user)
    connections = profile.connections.count()
    excluded_ids = {profile.id}
    excluded_ids.update(profile.connections.values_list("id", flat=True))
    excluded_ids.update(ConnectionRequest.objects.filter(
        sender=profile, status=ConnectionRequest.Status.PENDING
    ).values_list("recipient_id", flat=True))
    excluded_ids.update(ConnectionRequest.objects.filter(
        recipient=profile, status=ConnectionRequest.Status.PENDING
    ).values_list("sender_id", flat=True))
    profiles = Profile.objects.exclude(id__in=excluded_ids).order_by('-id')

    page = 1
    paginator = Paginator(profiles, per_page=Pagination.max_limit)
    try :
        profiles = paginator.page(number=page)
    except EmptyPage:
        profiles = []

    requests = ConnectionRequest.objects.filter(
        recipient=profile, status=ConnectionRequest.Status.PENDING
    ).select_related("sender")

    paginator = Paginator(requests, per_page=Pagination.max_limit)
    try:
        requests = paginator.page(number=page)
    except EmptyPage:
        request = []

    login_streak = profile.login_streak
    posts = Post.objects.select_related('by').filter(by=profile).order_by('-id')

    paginator = Paginator(posts, per_page=Pagination.max_limit)
    try:
        posts = paginator.page(number=page)
    except EmptyPage:
        posts = []


    
    if profile.user.is_staff:
        user_avatar = profile.admin_profile
    else:
        user_avatar = profile.avatar_url

    return Response({
        "profile": profile,
        "profiles": profiles,
        "requests": requests,
        "connections": connections,
        "privet": profile.privet,
        "user_avatar": user_avatar,
        "login_streak":login_streak,
        "posts":posts
    },
    template_name= "core/profile.html"
    )

@api_view(['GET'])
@throttle_classes([ProfileThrottle])
@renderer_classes([TemplateHTMLRenderer, JSONRenderer])
@login_required
def global_profile(request, user_id):
    profile = get_object_or_404(Profile, user_id=user_id)
    if profile.user_id == request.user.id:
        return redirect("core:user_profile")

    viewer = request.user.profile
    is_connected = profile.connections.filter(id=viewer.id).exists()
    outgoing_request = ConnectionRequest.objects.filter(
        sender=viewer, recipient=profile, status=ConnectionRequest.Status.PENDING
    ).first()
    incoming_request = ConnectionRequest.objects.filter(
        sender=profile, recipient=viewer, status=ConnectionRequest.Status.PENDING
    ).first()
    posts = Post.objects.select_related('by').filter(by=profile)
    # post_comment = PostComment.objects.select_related(['by', 'to']).get(to__in=posts)


    return Response( {
        "profile": profile,
        "banned":profile.banned,
        "connections": profile.connections.count(),
        "login_streak": profile.login_streak,
        "is_connected": is_connected,
        "outgoing_request": outgoing_request,
        "incoming_request": incoming_request,
        "posts":posts,
    },
    template_name="core/public_profile.html"
    )


@api_view(['GET'])
@renderer_classes([TemplateHTMLRenderer, JSONRenderer])
@throttle_classes([ConnectionThrottle])
def public_profile_user_conn(request, user_id):
    profile = get_object_or_404(Profile, user=user_id)
    if not request.user.is_authenticated:
        return redirect("core:login")
    if (
        profile.privet
        and profile.user_id != request.user.id
        and not profile.connections.filter(id=request.user.profile.id).exists()
    ):
        return HttpResponseForbidden("This profile's connections are private.")
    connections = profile.connections.all()
    return Response( {"connections": connections}, template_name="core/connection.html")




@login_required
def edit_profile(request):
    profile = get_object_or_404(Profile, user=request.user)
    form = ProfileEditForm(request.POST or None, instance=profile)

    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("core:user_profile")

    return render(request, "core/edit_profile.html", {"form": form})


@login_required
def send_request(request, res_id):
    sender = Profile.objects.get(user_id=request.user.id)
    recipient = Profile.objects.get(user_id=res_id)

    if recipient.banned:
        messages.error(request, message="This account is banned")
        return redirect("core:user_profile")

    try:
        conn_request = ConnectionRequest()


        conn_request.sender=sender
        conn_request.recipient=recipient
        conn_request.save()
        return redirect(request.META.get("REFERER") or "core:user_profile")
    except IntegrityError:
        return messages.error(request, message="You are rejected to the user")


# NEED REVERSE URL CORRECTION
@login_required
def accept_request(request, req_id):
    print(request.user.profile.id, req_id)
    req = ConnectionRequest.objects.get(id=req_id, recipient_id=request.user.profile.id)
    req.accept()
    return redirect(request.META.get("HTTP_REFERER") or "core:user_profile")


@login_required
def reject_request(request, req_id):
    req = ConnectionRequest.objects.get(id=req_id, recipient_id=request.user.profile.id)
    print(req)
    req.reject()
    return redirect(request.META.get("HTTP_REFERER") or "core:user_profile")


@login_required
@require_POST
def api_send_request(request, recipient_id):
    sender = request.user.profile
    recipient = get_object_or_404(Profile, user_id=recipient_id)

    if sender == recipient:
        return JsonResponse({"error": "You cannot send a connection request to yourself."}, status=400)
    if recipient.banned:
        return JsonResponse({"error": "This account is banned."}, status=400)
    if sender.connections.filter(id=recipient.id).exists():
        return JsonResponse({"error": "You are already connected.", "status": "connected"}, status=409)

    connection_request = ConnectionRequest.objects.filter(sender=sender, recipient=recipient).first()
    if connection_request:
        if connection_request.status == ConnectionRequest.Status.PENDING:
            return JsonResponse({"error": "Request already sent.", "status": "sent"}, status=409)
        if connection_request.status == ConnectionRequest.Status.ACCEPTED:
            return JsonResponse({"error": "You are already connected.", "status": "connected"}, status=409)
        connection_request.status = ConnectionRequest.Status.PENDING
        connection_request.save(update_fields=("status",))
        return JsonResponse({"status": "sent", "request_id": connection_request.id})

    connection_request = ConnectionRequest.objects.create(sender=sender, recipient=recipient)
    return JsonResponse({"status": "sent", "request_id": connection_request.id}, status=201)


@login_required
@require_POST
def api_accept_request(request, request_id):
    connection_request = get_object_or_404(
        ConnectionRequest,
        id=request_id,
        recipient=request.user.profile,
        status=ConnectionRequest.Status.PENDING,
    )
    connection_request.accept()
    return JsonResponse({
        "status": "connected",
        "connection_count": request.user.profile.connections.count(),
    })


@login_required
@require_POST
def api_reject_request(request, request_id):
    connection_request = get_object_or_404(
        ConnectionRequest,
        id=request_id,
        recipient=request.user.profile,
        status=ConnectionRequest.Status.PENDING,
    )
    connection_request.reject()
    return JsonResponse({"status": "declined"})


@login_required
@require_POST
def api_like_post(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    profile = request.user.profile

    if post.like_by.filter(id=profile.id).exists():
        post.like_by.remove(profile)
    else:
        post.like_by.add(profile)
        post.dislike_by.remove(profile)

    post.like = post.like_by.count()
    post.dislike = post.dislike_by.count()
    post.save(update_fields=("like", "dislike"))
    return JsonResponse({
        "liked": post.like_by.filter(id=profile.id).exists(),
        "disliked": post.dislike_by.filter(id=profile.id).exists(),
        "like_count": post.like,
        "dislike_count": post.dislike,
    })


@login_required
@require_POST
def api_dislike_post(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    profile = request.user.profile

    if post.dislike_by.filter(id=profile.id).exists():
        post.dislike_by.remove(profile)
    else:
        post.dislike_by.add(profile)
        post.like_by.remove(profile)

    post.like = post.like_by.count()
    post.dislike = post.dislike_by.count()
    post.save(update_fields=("like", "dislike"))
    return JsonResponse({
        "liked": post.like_by.filter(id=profile.id).exists(),
        "disliked": post.dislike_by.filter(id=profile.id).exists(),
        "like_count": post.like,
        "dislike_count": post.dislike,
    })


@login_required
@require_POST
def api_comment_post(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    text = request.POST.get("comment").strip()
    if profanity.contains_profanity(text=text):
        profile = Profile.objects.get(user=request.user)
        profile.banned = True
        profile.save()
        logout(request)
        return JsonResponse({"error":"You are banned"}, status=400)
    if not text:
        return JsonResponse({"error": "Comment cannot be empty."}, status=400)
    if len(text) > 255:
        return JsonResponse({"error": "Comment is too long."}, status=400)

    comment = PostComment.objects.create(by=request.user.profile, comment=text)
    post.comments.add(comment)
    profile = comment.by
    avatar = profile.admin_profile if profile.user.is_staff else profile.avatar_url
    return JsonResponse({
        "id": comment.id,
        "text": comment.comment,
        "author": comment.by.name,
        "username": comment.by.username,
        "avatar": avatar,
        "like_url": reverse("core:comment_like", args=[comment.id]),
        "dislike_url": reverse("core:comment_dislike", args=[comment.id]),
    }, status=201)


@api_view(['GET'])
@renderer_classes([TemplateHTMLRenderer, JSONRenderer])
def discover_profiles(request):
    query = request.GET.get("q", "").strip()
    profiles = Profile.objects.select_related("user").all().order_by("-id")

    if query:
        profiles = profiles.filter(
            Q(name__icontains=query)
            | Q(user__username__icontains=query)
            | Q(role__icontains=query)
            | Q(bio__icontains=query)
        )

    paginator = Paginator(profiles, per_page=Pagination.max_limit)
    profiles_page = paginator.get_page(request.GET.get("page", 1))

    if request.GET.get("format") == "json":
        results = []
        for profile in profiles_page:
            results.append({
                "name": profile.name,
                "username": profile.username,
                "role": profile.get_role_display(),
                "avatar": profile.admin_profile if profile.user.is_staff else profile.avatar_url,
                "login_streak": profile.login_streak,
                "url": reverse("core:global_profile", args=[profile.user_id]),
            })
        return JsonResponse({
            "profiles": results,
            "page": profiles_page.number,
            "num_pages": paginator.num_pages,
            "has_previous": profiles_page.has_previous(),
            "has_next": profiles_page.has_next(),
        })

    return Response( {
        "profiles": profiles_page,
        "query": query,
    }, template_name="core/search.html"
    )


@login_required
def user_post(request, profile_id):

    if request.method == "POST":
        by = Profile.objects.get(id=profile_id)
        message = request.POST.get('message')
        post = Post()
        post.by = by
        post.text = message
        post.save()
        return redirect("core:user_profile")


    return render(request, "core/post.html")


@login_required
def like_post(request, post_id):
    profile = Profile.objects.get(user_id=request.user.id)
    post = Post.objects.get(id=post_id)

    if profile in post.like_by.all():
        post.like_by.remove(profile)
        post.like = max(post.like - 1, 0)
    else:
        post.like_by.add(profile)
        post.like += 1

    post.save()
    return redirect(request.META.get("HTTP_REFERER") or "core:user_profile")


@login_required
def dislike_post(request, post_id):
    profile = Profile.objects.get(user_id=request.user.id)
    post = Post.objects.get(id=post_id)

    if profile in post.like_by.all():
        post.like_by.remove(profile)
        post.like = max(post.like - 1, 0)

    else:
        post.dislike += 1

    post.save()
    return redirect(request.META.get("HTTP_REFERER") or "core:user_profile")


@login_required
@require_POST
def like_comment(request, comment_id):
    comment = get_object_or_404(PostComment, id=comment_id)
    profile = request.user.profile

    if comment.like_by.filter(id=profile.id).exists():
        comment.like_by.remove(profile)
    else:
        comment.like_by.add(profile)
        comment.dislike_by.remove(profile)

    comment.like = comment.like_by.count()
    comment.dislike = comment.dislike_by.count()
    comment.save(update_fields=("like", "dislike"))
    return JsonResponse({
        "liked": comment.like_by.filter(id=profile.id).exists(),
        "disliked": comment.dislike_by.filter(id=profile.id).exists(),
        "like_count": comment.like,
        "dislike_count": comment.dislike,
    })


@login_required
@require_POST
def dislike_comment(request, comment_id):
    comment = get_object_or_404(PostComment, id=comment_id)
    profile = request.user.profile

    if comment.dislike_by.filter(id=profile.id).exists():
        comment.dislike_by.remove(profile)
    else:
        comment.dislike_by.add(profile)
        comment.like_by.remove(profile)

    comment.like = comment.like_by.count()
    comment.dislike = comment.dislike_by.count()
    comment.save(update_fields=("like", "dislike"))
    return JsonResponse({
        "liked": comment.like_by.filter(id=profile.id).exists(),
        "disliked": comment.dislike_by.filter(id=profile.id).exists(),
        "like_count": comment.like,
        "dislike_count": comment.dislike,
    })