
from django.contrib import admin
from django.urls import path
from django.contrib.auth.views import LoginView, LogoutView

from chats.views import (
    home,
    chat_messages_api,
    download_attachment,
)


urlpatterns = [
    path(
        'admin/',
        admin.site.urls
    ),

    path(
        'login/',
        LoginView.as_view(
            template_name='registration/login.html',
            next_page='home'
        ),
        name='login'
    ),

    path(
        'logout/',
        LogoutView.as_view(
            next_page='login'
        ),
        name='logout'
    ),

    path(
        'api/chats/<int:chat_id>/messages/',
        chat_messages_api,
        name='chat_messages_api'
    ),

    path(
        'attachments/<int:attachment_id>/download/',
        download_attachment,
        name='download_attachment'
    ),

    path(
        '',
        home,
        name='home'
    ),
]
