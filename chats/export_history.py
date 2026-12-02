
from io import BytesIO
from pathlib import Path

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.views.decorators.http import require_GET

from docx import Document
from openpyxl import Workbook

from .models import Chat


@login_required(login_url='login')
@require_GET
def export_chat_history(request, chat_id, file_format):

    # Проверяем роль пользователя
    allowed = (
        request.user.is_superuser
        or request.user.groups.filter(
            name__in=['Администратор', 'Руководитель']
        ).exists()
    )

    if not allowed:
        raise PermissionDenied(
            'У вас нет прав на экспорт переписки.'
        )

    # Проверяем, что пользователь участвует в чате
    chat = get_object_or_404(
        Chat,
        pk=chat_id,
        participants__user=request.user
    )

    history = (
        chat.messages
        .select_related('sender')
        .prefetch_related('attachments')
        .order_by('created_at', 'id')
    )

    # Выгрузка в Word
    if file_format == 'docx':

        document = Document()

        document.add_heading(
            f'История переписки №{chat.pk}',
            level=1
        )

        for message in history:

            sender = (
                message.sender.get_full_name()
                or message.sender.username
            )

            date = timezone.localtime(
                message.created_at
            ).strftime('%d.%m.%Y %H:%M')

            paragraph = document.add_paragraph()

            heading = paragraph.add_run(
                f'{date} — {sender}'
            )
            heading.bold = True

            if message.text:
                paragraph.add_run(
                    '\n' + message.text
                )

            for attachment in message.attachments.all():
                filename = Path(
                    attachment.file.name
                ).name

                paragraph.add_run(
                    f'\nВложение: {filename}'
                )

        output = BytesIO()
        document.save(output)
        output.seek(0)

        return FileResponse(
            output,
            as_attachment=True,
            filename=f'chat_{chat.pk}_history.docx',
            content_type=(
                'application/vnd.openxmlformats-officedocument.'
                'wordprocessingml.document'
            )
        )

    # Выгрузка в Excel
    elif file_format == 'xlsx':

        workbook = Workbook()
        worksheet = workbook.active
        worksheet.title = 'История переписки'

        worksheet.append([
            'Дата и время',
            'Отправитель',
            'Текст сообщения',
            'Вложения'
        ])

        for message in history:

            sender = (
                message.sender.get_full_name()
                or message.sender.username
            )

            date = timezone.localtime(
                message.created_at
            ).strftime('%d.%m.%Y %H:%M')

            filenames = ', '.join(
                Path(attachment.file.name).name
                for attachment in message.attachments.all()
            )

            # Не позволяем тексту стать формулой Excel
            def safe_text(value):
                if value.startswith(('=', '+', '-', '@')):
                    return "'" + value
                return value

            worksheet.append([
                date,
                safe_text(sender),
                safe_text(message.text),
                safe_text(filenames)
            ])

        worksheet.column_dimensions['A'].width = 20
        worksheet.column_dimensions['B'].width = 25
        worksheet.column_dimensions['C'].width = 65
        worksheet.column_dimensions['D'].width = 40

        output = BytesIO()
        workbook.save(output)
        output.seek(0)

        return FileResponse(
            output,
            as_attachment=True,
            filename=f'chat_{chat.pk}_history.xlsx',
            content_type=(
                'application/vnd.openxmlformats-officedocument.'
                'spreadsheetml.sheet'
            )
        )

    raise Http404('Неподдерживаемый формат документа')
