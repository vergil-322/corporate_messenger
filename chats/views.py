
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import (
    render,
    redirect,
    get_object_or_404
)
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_GET

from .models import Chat, ChatParticipant, Message


User = get_user_model()


@login_required(login_url='login')
def home(request):

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'create_chat':
            user_id = request.POST.get('user_id', '')

            if user_id.isdecimal():
                employee = User.objects.filter(
                    pk=int(user_id),
                    is_active=True
                ).exclude(
                    pk=request.user.pk
                ).first()

                if employee:
                    with transaction.atomic():
                        existing_chat = None

                        user_chats = Chat.objects.filter(
                            is_group=False,
                            participants__user=request.user
                        ).distinct()

                        for chat in user_chats:
                            participant_ids = set(
                                chat.participants.values_list(
                                    'user_id',
                                    flat=True
                                )
                            )

                            if participant_ids == {
                                request.user.pk,
                                employee.pk
                            }:
                                existing_chat = chat
                                break

                        if existing_chat:
                            chat = existing_chat
                        else:
                            chat = Chat.objects.create(
                                is_group=False
                            )

                            ChatParticipant.objects.bulk_create([
                                ChatParticipant(
                                    chat=chat,
                                    user=request.user
                                ),
                                ChatParticipant(
                                    chat=chat,
                                    user=employee
                                )
                            ])

                    return redirect(
                        f"{reverse('home')}?chat={chat.pk}"
                    )

        elif action == 'send_message':
            chat_id = request.POST.get('chat_id', '')
            text = request.POST.get('text', '').strip()

            if chat_id.isdecimal():
                chat = Chat.objects.filter(
                    pk=int(chat_id),
                    participants__user=request.user
                ).first()

                if chat:
                    if text and len(text) <= 5000:
                        Message.objects.create(
                            chat=chat,
                            sender=request.user,
                            text=text
                        )

                    return redirect(
                        f"{reverse('home')}?chat={chat.pk}"
                    )

        return redirect('home')

    employees = User.objects.filter(
        is_active=True
    ).exclude(
        pk=request.user.pk
    ).order_by('first_name', 'username')

    chats = Chat.objects.filter(
        participants__user=request.user
    ).distinct().prefetch_related(
        'participants__user'
    ).order_by('-created_at')

    chat_list = []

    for chat in chats:
        other_users = [
            participant.user
            for participant in chat.participants.all()
            if participant.user_id != request.user.pk
        ]

        if chat.is_group:
            chat_name = chat.title or f'Группа №{chat.pk}'
        elif other_users:
            other = other_users[0]
            chat_name = (
                other.get_full_name() or other.username
            )
        else:
            chat_name = chat.title or f'Чат №{chat.pk}'

        chat_list.append({
            'id': chat.pk,
            'name': chat_name,
            'is_group': chat.is_group
        })

    selected_chat = None
    chat_messages = []

    requested_chat_id = request.GET.get('chat', '')

    if requested_chat_id.isdecimal():
        selected_chat = chats.filter(
            pk=int(requested_chat_id)
        ).first()

    if selected_chat is None and chat_list:
        selected_chat = chats.filter(
            pk=chat_list[0]['id']
        ).first()

    if selected_chat:
        recent_messages = selected_chat.messages.select_related(
            'sender'
        ).order_by('-created_at')[:100]

        chat_messages = list(reversed(recent_messages))

    return render(request, 'home.html', {
        'employees': employees,
        'chat_list': chat_list,
        'selected_chat': selected_chat,
        'chat_messages': chat_messages,
    })


@login_required(login_url='login')
@require_GET
def chat_messages_api(request, chat_id):

    chat = get_object_or_404(
        Chat,
        pk=chat_id,
        participants__user=request.user
    )

    recent_messages = list(
        chat.messages.select_related(
            'sender'
        ).order_by('-created_at')[:100]
    )

    recent_messages.reverse()

    messages_data = []

    for message in recent_messages:
        sender_name = (
            message.sender.get_full_name()
            or message.sender.username
        )

        messages_data.append({
            'id': message.pk,
            'sender': sender_name,
            'text': message.text,
            'created_at': timezone.localtime(
                message.created_at
            ).strftime('%d.%m.%Y %H:%M'),
            'is_own': (
                message.sender_id == request.user.pk
            )
        })

    response = JsonResponse({
        'messages': messages_data
    })

    response['Cache-Control'] = 'no-store'

    return response
