from django.core.exceptions import ValidationError
from django.conf import settings
from django.db import models, transaction
from django.db.models import F, Q
from django.utils import timezone
from datetime import timedelta
from django.templatetags.static import static




class Profile(models.Model):
    class Role(models.TextChoices):
        STUDENT = "student", "Student"
        FACULTY = "faculty", "Faculty"
        HOD = "hod", "Head of Department"
        PRINCIPAL = "principal", "Principal"

    class Avatar(models.TextChoices):
        AVATAR_1 = "avatar_1", "Avatar 1"
        AVATAR_2 = "avatar_2", "Avatar 2"
        AVATAR_3 = "avatar_3", "Avatar 3"
        AVATAR_4 = "avatar_4", "Avatar 4"
        AVATAR_5 = "avatar_5", "Avatar 5"
        AVATAR_6 = "avatar_6", "Avatar 6"

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
    )
    
    # username = models.CharField(max_length=150)
    name = models.CharField(max_length=150)
    profile_pic = models.CharField(
        max_length=32,
        choices=Avatar.choices,
        default=Avatar.AVATAR_1,
    )
    role = models.CharField(
        max_length=10,
        choices=Role.choices,
        default=Role.STUDENT,
    )
    bio = models.CharField(max_length=500, blank=True)
    login_streak = models.PositiveIntegerField(default=0)
    last_seen = models.DateField(null=True, blank=True)
    connections = models.ManyToManyField("self", symmetrical=True, blank=True)
    requests = models.ManyToManyField(
        "self",
        through="ConnectionRequest",
        through_fields=("sender", "recipient"),
        symmetrical=False,
        related_name="incoming_requests",
        blank=True,
    )
    privet = models.BooleanField(default=False)
    banned = models.BooleanField(default=False)

    @property
    def username(self):
        return self.user.get_username()

    @property
    def email(self):
        return self.user.email

    @property
    def avatar_url(self):
        return static(f"avatars/{self.profile_pic}.png")

    @property
    def admin_profile(self):
        return static(f"avatars/deba_1.png")

    def __str__(self):
        return self.username

    def update_streak(self):
        today = timezone.localdate()
        if self.last_seen == today:
            return  
        if self.last_seen == today - timedelta(days=1):
            self.login_streak += 1 
        else:
            self.login_streak = 1   
        self.last_seen = today
        self.save(update_fields=["login_streak", "last_seen"])















class ConnectionRequest(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        ACCEPTED = "accepted", "Accepted"
        DECLINED = "declined", "Declined"

    sender = models.ForeignKey(
        Profile,
        on_delete=models.CASCADE,
        related_name="sent_connection_requests",
    )
    recipient = models.ForeignKey(
        Profile,
        on_delete=models.CASCADE,
        related_name="received_connection_requests",
    )
    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.PENDING,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=("sender", "recipient"),
                name="unique_connection_request",
            ),
            models.CheckConstraint(
                condition=~Q(sender=F("recipient")),
                name="connection_request_not_self",
            ),
        ]
        ordering = ("-created_at",)

    def __str__(self):
        return f"{self.sender} -> {self.recipient} ({self.status})"

    @transaction.atomic
    def accept(self):
        if self.status != self.Status.PENDING:
            raise ValidationError("Only pending connection requests can be accepted.")

        self.sender.connections.add(self.recipient)
        self.status = self.Status.ACCEPTED
        self.save(update_fields=("status",))

    @transaction.atomic
    def reject(self):
        if self.status != self.Status.PENDING:
            raise ValidationError("Only pending connection requests can be rejected.")\

        self.status = self.Status.DECLINED
        self.save(update_fields=("status", ))

class PostComment(models.Model):
    by = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name="user_comment", null=True, blank=True)
    comment = models.CharField(max_length=255)
    at = models.DateTimeField(auto_now_add=True)
    like = models.PositiveIntegerField(default=0)
    like_by = models.ManyToManyField(Profile, related_name="liked_by_to_comment", blank=True)
    dislike = models.PositiveIntegerField(default=0)
    dislike_by = models.ManyToManyField(Profile, related_name="disliked_by_to_comment", blank=True)



    def __str__(self):
        return f"{self.by} -> {self.comment}"

class Post(models.Model):
    by = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name="user_post")
    text = models.CharField(null=True, blank=True)
    posted_at = models.DateTimeField(auto_now_add=True)
    like = models.PositiveIntegerField(default=0)
    dislike = models.PositiveIntegerField(default=0)
    like_by = models.ManyToManyField(Profile, related_name="liked_by", blank=True)
    dislike_by = models.ManyToManyField(Profile, related_name="disliked_by", blank=True)
    comments = models.ManyToManyField(PostComment, related_name="post_reply", blank=True)


    def __str__(self):
        return f"{self.by} -> {self.text}"





class PersonalChat(models.Model):
    ...