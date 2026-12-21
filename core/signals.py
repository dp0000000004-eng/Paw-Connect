from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Profile


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_profile_for_user(sender, instance, created, **kwargs):
    if created:
        name = " ".join(
            part for part in (instance.first_name, instance.last_name) if part
        )
        Profile.objects.create(
            user=instance,
            name=name or instance.get_username(),
        )
