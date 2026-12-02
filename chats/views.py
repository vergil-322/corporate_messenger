
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import render, redirect
from django.urls import reverse

from .models import Chat, ChatParticipant, Message


User = get_user_model()


@login_required(login_url='login')
def home(request):

    # Обработка действий пользователя
    if request.method == 'POST':
        action = request.POST.get('action')

        # Создание личной переписки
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

        # Отправка сообщения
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

    # Список сотрудников
    employees = User.objects.filter(
        is_active=True
    ).exclude(
        pk=request.user.pk
    ).order_by('first_name', 'username')

    # Чаты текущего пользователя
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

    # Выбор активного чата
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

    # Загрузка истории переписки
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
