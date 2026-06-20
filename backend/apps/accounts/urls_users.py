from django.urls import path

from apps.accounts.views_users import AvatarUploadView, UserDetailView, UserListView

urlpatterns = [
    path("", UserListView.as_view(), name="user-list"),
    path("me/avatar", AvatarUploadView.as_view(), name="user-avatar"),
    path("<uuid:pk>", UserDetailView.as_view(), name="user-detail"),
]
