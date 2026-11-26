from django.db import models
from django.conf import settings

class Room(models.Model):

    name = models.CharField(max_length=50)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL,
                                   related_name='rooms', on_delete=models.CASCADE)

    class Meta:
        verbose_name = 'Комната'
        verbose_name_plural = 'Комнаты'

    def __str__(self):
        return f"{self.name}: {self.created_by}"


class RoomMember(models.Model):

    user = models.ForeignKey(settings.AUTH_USER_MODEL, related_name='room_memberships', on_delete=models.CASCADE)
    room = models.ForeignKey(Room, related_name='members', on_delete=models.CASCADE)

    class Meta:
        verbose_name = 'Участник комнаты'
        verbose_name_plural = 'Участники комнаты'
        unique_together = ('user', 'room')


    def __str__(self):
        return f"{self.user}: {self.room}"


class Message(models.Model):

    author = models.ForeignKey(settings.AUTH_USER_MODEL, related_name='messages', on_delete=models.CASCADE)
    text = models.CharField(max_length=500, blank=True, null=True)
    room = models.ForeignKey(Room, related_name='messages', on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Сообщение'
        verbose_name_plural = 'Сообщения'

    def __str__(self):
        return f"{self.author}: {self.text}"
