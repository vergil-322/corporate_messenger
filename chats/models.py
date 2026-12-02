
from django.db import models
from django.conf import settings


class Department(models.Model):
    name = models.CharField(
        max_length=150,
        unique=True,
        verbose_name='Название подразделения'
    )

    description = models.TextField(
        blank=True,
        verbose_name='Описание'
    )

    class Meta:
        verbose_name = 'Подразделение'
        verbose_name_plural = 'Подразделения'

    def __str__(self):
        return self.name


class EmployeeProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='employee_profile',
        verbose_name='Пользователь'
    )

    department = models.ForeignKey(
        Department,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='employees',
        verbose_name='Подразделение'
    )

    position = models.CharField(
        max_length=150,
        blank=True,
        verbose_name='Должность'
    )

    class Meta:
        verbose_name = 'Профиль сотрудника'
        verbose_name_plural = 'Профили сотрудников'

    def __str__(self):
        return self.user.get_full_name() or self.user.username


class Chat(models.Model):
    title = models.CharField(
        max_length=150,
        blank=True,
        verbose_name='Название чата'
    )

    is_group = models.BooleanField(
        default=False,
        verbose_name='Групповой чат'
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата создания'
    )

    class Meta:
        verbose_name = 'Чат'
        verbose_name_plural = 'Чаты'

    def __str__(self):
        return self.title or f'Чат №{self.pk}'


class ChatParticipant(models.Model):
    chat = models.ForeignKey(
        Chat,
        on_delete=models.CASCADE,
        related_name='participants',
        verbose_name='Чат'
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='chat_memberships',
        verbose_name='Сотрудник'
    )

    joined_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата присоединения'
    )

    class Meta:
        verbose_name = 'Участник чата'
        verbose_name_plural = 'Участники чатов'
        constraints = [
            models.UniqueConstraint(
                fields=['chat', 'user'],
                name='unique_chat_participant'
            )
        ]

    def __str__(self):
        return f'{self.user} — {self.chat}'


class Message(models.Model):
    chat = models.ForeignKey(
        Chat,
        on_delete=models.CASCADE,
        related_name='messages',
        null=True,
        blank=True,
        verbose_name='Чат'
    )

    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='sent_messages',
        verbose_name='Отправитель'
    )

    text = models.TextField(
        verbose_name='Текст сообщения'
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата отправки'
    )

    class Meta:
        ordering = ['created_at']
        verbose_name = 'Сообщение'
        verbose_name_plural = 'Сообщения'

    def __str__(self):
        return f'{self.sender}: {self.text[:50]}'

class MessageAttachment(models.Model):
    message = models.ForeignKey(
        Message,
        on_delete=models.CASCADE,
        related_name='attachments',
        verbose_name='Сообщение'
    )

    file = models.FileField(
        upload_to='message_attachments/',
        verbose_name='Файл'
    )

    uploaded_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата загрузки'
    )

    class Meta:
        verbose_name = 'Вложение'
        verbose_name_plural = 'Вложения'

    def __str__(self):
        return self.file.name


class MessageReadStatus(models.Model):
    message = models.ForeignKey(
        Message,
        on_delete=models.CASCADE,
        related_name='read_statuses',
        verbose_name='Сообщение'
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='message_read_statuses',
        verbose_name='Сотрудник'
    )

    read_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата прочтения'
    )

    class Meta:
        verbose_name = 'Статус прочтения'
        verbose_name_plural = 'Статусы прочтения'
        constraints = [
            models.UniqueConstraint(
                fields=['message', 'user'],
                name='unique_message_read_status'
            )
        ]

    def __str__(self):
        return f'{self.user} - сообщение №{self.message_id}'


class Notification(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notifications',
        verbose_name='Получатель'
    )

    text = models.TextField(
        verbose_name='Текст уведомления'
    )

    is_read = models.BooleanField(
        default=False,
        verbose_name='Прочитано'
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата создания'
    )

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Уведомление'
        verbose_name_plural = 'Уведомления'

    def __str__(self):
        return f'Уведомление для {self.user}'


class Feedback(models.Model):
    name = models.CharField(
        max_length=150,
        verbose_name='Имя отправителя'
    )

    email = models.EmailField(
        verbose_name='Электронная почта'
    )

    message = models.TextField(
        verbose_name='Текст обращения'
    )

    is_resolved = models.BooleanField(
        default=False,
        verbose_name='Обращение обработано'
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата обращения'
    )

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Обращение'
        verbose_name_plural = 'Обращения'

    def __str__(self):
        return f'Обращение от {self.name}'
