from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncWebsocketConsumer
import json

from django.contrib.auth.models import AnonymousUser

from chat.models import Message

from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncWebsocketConsumer
import json
from django.contrib.auth.models import AnonymousUser
from chat.models import Message


class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.room_id = self.scope['url_route']['kwargs']['room_id']
        self.room_group_name = f'chat_{self.room_id}'

        self.user = self.scope.get("user", AnonymousUser())
        if self.user.is_anonymous:
            await self.close()
            return

        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        await self.accept()

        # Отправляем статус, что юзер зашел
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'user_status',
                'username': self.user.username,
                'action': 'join'
            }
        )

    @database_sync_to_async
    def save_message(self, room_id, user, message_text):
        return Message.objects.create(
            room_id=room_id,
            author=user,
            text=message_text
        )

    async def disconnect(self, close_code):
        if hasattr(self, 'room_group_name'):
            # Отправляем статус, что юзер вышел
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'user_status',
                    'username': self.user.username,
                    'action': 'leave'
                }
            )
            await self.channel_layer.group_discard(
                self.room_group_name,
                self.channel_name
            )

    async def receive(self, text_data):
        text_data_json = json.loads(text_data)

        if text_data_json.get('type') == 'typing':
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'typing_status',
                    'username': self.user.username,
                    'is_typing': text_data_json.get('is_typing', False)
                }
            )
            return  # Выходим, чтобы не сохранять это как сообщение
            # ЕСЛИ ПРИШЛО УДАЛЕНИЕ — ОБРАБАТЫВАЕМ И ВЫХОДИМ
        if text_data_json.get('type') == 'delete_message':
            msg_id = text_data_json.get('message_id')
            # await self.delete_message_db(msg_id, self.user)
            await self.channel_layer.group_send(
                self.room_group_name,
                {'type': 'message_deleted', 'message_id': msg_id}
            )
            return  # <-- ВАЖНО: ВЫХОДИМ, ЧТОБЫ НЕ ИСКАТЬ 'message'

        message = text_data_json['message']

        msg_obj = await self.save_message(self.room_id, self.scope["user"], message)

        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'chat_message',
                'message': message,
                'username': self.user.username,
                'message_id': msg_obj.id,
            }
        )

    async def chat_message(self, event):
        message = event['message']
        await self.send(text_data=json.dumps({
            'type': 'chat',
            'message': message,
            'username': event.get('username', 'Unknown'),
            'message_id': event['message_id']
        }))

    async def user_status(self, event):
        await self.send(text_data=json.dumps({
            'type': 'status',
            'username': event['username'],
            'action': event['action']
        }))

    async def typing_status(self, event):
        await self.send(text_data=json.dumps({
            'type': 'typing',
            'username': event['username'],
            'is_typing': event['is_typing']
        }))