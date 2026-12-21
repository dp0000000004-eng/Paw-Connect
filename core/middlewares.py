from .models import Profile
from django.utils import timezone



class LastSeenMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.user.is_authenticated:
            profile = getattr(request.user, "profile", None)
            if profile:
                profile.update_streak()
                Profile.objects.filter(pk=profile.pk).update(last_seen=timezone.now())
        return self.get_response(request)