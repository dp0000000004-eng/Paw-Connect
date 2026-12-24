from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

app_name = "core"

urlpatterns = [
    path("accounts/logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("user/", views.user_profile, name="user_profile"),
    # Render the HTML of user profile
    path("user/connections/<int:user_id>", views.public_profile_user_conn, name="user_conn"),
    path("edit-profile/", views.edit_profile, name="edit_profile"),
    path("send-request/<int:res_id>", views.send_request, name="send"),
    path("accept-request/<int:req_id>", views.accept_request, name="accept_req"),
    path("reject-request/<int:req_id>", views.reject_request, name="reject_req"),
    path('user/global-profile/<int:user_id>', views.global_profile, name="global_profile"),
    path('users-discover/', views.discover_profiles, name="dicover"),
    path('user/draft-post/<int:profile_id>/', views.user_post , name="user_post"),
    path('post-like/<int:post_id>/', views.like_post, name="like"),
    path('post-dislike/<int:post_id>/', views.dislike_post, name="dislike"),
    path('api/connection-request/<int:recipient_id>/', views.api_send_request, name="api_send_request"),
    path('api/connection-request/<int:request_id>/accept/', views.api_accept_request, name="api_accept_request"),
    path('api/connection-request/<int:request_id>/reject/', views.api_reject_request, name="api_reject_request"),
    path('api/post/<int:post_id>/like/', views.api_like_post, name="api_like_post"),
    path('api/post/<int:post_id>/dislike/', views.api_dislike_post, name="api_dislike_post"),
    path('api/post/<int:post_id>/comment/', views.api_comment_post, name="api_comment_post"),
    path('api/comment/<int:comment_id>/like/', views.like_comment, name="comment_like"),
    path('api/comment/<int:comment_id>/dislike/', views.dislike_comment, name="comment_dislike"),
]