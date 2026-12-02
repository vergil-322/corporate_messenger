
from django.contrib import admin
from django.urls import path
from django.contrib.auth.views import LoginView, LogoutView

from chats.views import (
    home,
    chat_messages_api,
    download_attachment,
)

from chats.export_history import export_chat_history
from chats.cabinet import cabinet
from chats.public_pages import public_page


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
        'chats/<int:chat_id>/export/<str:file_format>/',
        export_chat_history,
        name='export_chat_history'
    ),

    path(
        'cabinet/<str:section>/',
        cabinet,
        name='cabinet'
    ),

    path(
        'info/<slug:slug>/',
        public_page,
        name='public_page'
    ),

    path(
        '',
        home,
        name='home'
    ),
]
