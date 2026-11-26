from django.contrib import admin
from .models import Room, RoomMember, Message

from django.contrib import admin
from .models import Room, RoomMember, Message


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'created_by') # Колонки в списке
    search_fields = ('name', 'created_by__username') # Поиск сверху
    list_filter = ('created_by',) # Фильтр справа
    ordering = ('-id',) # Сначала новые


@admin.register(RoomMember)
class RoomMemberAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'room')
    search_fields = ('user__username', 'room__name')
    list_filter = ('room',)


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('id', 'author', 'room', 'text', 'created_at') # Показываем комнату!
    search_fields = ('author__username', 'text')
    list_filter = ('room', 'created_at')
    readonly_fields = ('created_at', 'updated_at') # Их нельзя редактировать вручную
    ordering = ('-created_at',)