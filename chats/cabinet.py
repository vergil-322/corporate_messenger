
from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import Http404, HttpResponseNotAllowed
from django.shortcuts import render, redirect

from .models import (
    Chat,
    EmployeeProfile,
    Message,
    MessageAttachment,
    Feedback,
)


PAGE_TITLES = {
    'profile': 'Мой профиль',
    'chats': 'Мои чаты',
    'messages': 'Мои сообщения',
    'files': 'Мои файлы',
    'feedback': 'Обратная связь',
}


class FeedbackForm(forms.Form):
    name = forms.CharField(
        label='Имя',
        max_length=150
    )

    email = forms.EmailField(
        label='Электронная почта'
    )

    message = forms.CharField(
        label='Текст обращения',
        max_length=5000,
        widget=forms.Textarea
    )


@login_required(login_url='login')
def cabinet(request, section):

    if section not in PAGE_TITLES:
        raise Http404('Раздел не найден')

    if request.method == 'POST' and section != 'feedback':
        return HttpResponseNotAllowed(['GET'])

    context = {
        'section': section,
        'page_title': PAGE_TITLES[section],
        'sections': PAGE_TITLES.items(),
    }

    # Страница 1. Профиль сотрудника
    if section == 'profile':

        profile = EmployeeProfile.objects.filter(
            user=request.user
        ).select_related(
            'department'
        ).first()

        context['employee_profile'] = profile

        context['user_groups'] = (
            request.user.groups.all()
        )

    # Страница 2. Список переписок
    elif section == 'chats':

        chats = Chat.objects.filter(
            participants__user=request.user
        ).distinct().prefetch_related(
            'participants__user'
        ).order_by('-created_at')

        chat_rows = []

        for chat in chats:

            if chat.is_group:
                chat_name = (
                    chat.title or f'Группа №{chat.pk}'
                )

            else:
                other_user = None

                for participant in chat.participants.all():
                    if participant.user_id != request.user.pk:
                        other_user = participant.user
                        break

                if other_user:
                    chat_name = (
                        other_user.get_full_name()
                        or other_user.username
                    )
                else:
                    chat_name = f'Чат №{chat.pk}'

            chat_rows.append({
                'id': chat.pk,
                'name': chat_name,
                'created_at': chat.created_at,
            })

        context['chat_rows'] = chat_rows

    # Страница 3. Отправленные сообщения
    elif section == 'messages':

        context['sent_messages'] = (
            Message.objects.filter(
                sender=request.user
            ).select_related(
                'chat'
            ).order_by('-created_at')[:100]
        )

    # Страница 4. Отправленные файлы
    elif section == 'files':

        context['my_files'] = (
            MessageAttachment.objects.filter(
                message__sender=request.user
            ).select_related(
                'message__chat'
            ).order_by('-uploaded_at')[:100]
        )

    # Страница 5. Обратная связь
    elif section == 'feedback':

        initial_data = {
            'name': (
                request.user.get_full_name()
                or request.user.username
            ),
            'email': request.user.email,
        }

        form = FeedbackForm(
            request.POST if request.method == 'POST' else None,
            initial=initial_data
        )

        if request.method == 'POST' and form.is_valid():

            Feedback.objects.create(
                name=form.cleaned_data['name'],
                email=form.cleaned_data['email'],
                message=form.cleaned_data['message']
            )

            messages.success(
                request,
                'Обращение успешно отправлено.'
            )

            return redirect(
                'cabinet',
                section='feedback'
            )

        context['feedback_form'] = form

    return render(
        request,
        'cabinet.html',
        context
    )
