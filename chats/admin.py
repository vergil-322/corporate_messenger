
from django.contrib import admin
from .models import Chat, ChatParticipant, Message


@admin.register(Chat)
class ChatAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'is_group', 'created_at')
    list_filter = ('is_group', 'created_at')
    search_fields = ('title',)


@admin.register(ChatParticipant)
class ChatParticipantAdmin(admin.ModelAdmin):
    list_display = ('id', 'chat', 'user', 'joined_at')
    list_filter = ('joined_at',)
    search_fields = ('chat__title', 'user__username')


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('id', 'chat', 'sender', 'text', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('text', 'sender__username')
