from django.contrib import admin

from .models import ConnectionRequest, Profile, Post, PostComment

admin.site.register(Post)
admin.site.register(PostComment)


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("username", "name", "email", "role", "login_streak")
    list_filter = ("role",)
    search_fields = ("user__username", "name", "user__email")


@admin.register(ConnectionRequest)
class ConnectionRequestAdmin(admin.ModelAdmin):
    list_display = ("sender", "recipient", "status", "created_at")
    list_filter = ("status",)
    search_fields = ("sender__username", "recipient__username")
    readonly_fields = ("created_at",)
