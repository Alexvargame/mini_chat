import pytest
from channels.testing import WebsocketCommunicator
from channels.layers import get_channel_layer
from django.contrib.auth.models import User
from chat.models import Room, Message
from mini_chat.asgi import application
from rest_framework_simplejwt.tokens import AccessToken
from channels.db import database_sync_to_async

@pytest.fixture
def user(db):
    return User.objects.create_user(username='testuser', password='testpass')


@pytest.fixture
def room(db, user):
    return Room.objects.create(name='Test Room', created_by=user)


@pytest.mark.django_db(transaction=True)
async def test_websocket_connect_unauthorized(room):
    """Проверяем, что без токена WebSocket отключается."""
    # Подключаемся к комнате без токена
    communicator = WebsocketCommunicator(
        application, f"/ws/chat/{room.id}/"
    )

    # Пытаемся установить соединение
    connected, _ = await communicator.connect()

    # Соединение не должно установиться
    assert connected is False


@pytest.mark.django_db(transaction=True)
async def test_websocket_connect_authorized(room, user):
    """Проверяем, что с токеном WebSocket подключается."""
    # Генерируем токен для юзера
    token = str(AccessToken.for_user(user))

    # Подключаемся к комнате с токеном
    communicator = WebsocketCommunicator(
        application, f"/ws/chat/{room.id}/?token={token}"
    )

    # Пытаемся установить соединение
    connected, _ = await communicator.connect()

    # Соединение должно установиться
    assert connected is True

    # Отключаемся
    await communicator.disconnect()


@pytest.mark.django_db(transaction=True)
async def test_websocket_send_message(room, user):
    """Проверяем, что при отправке сообщения оно сохраняется и возвращается."""
    # Генерируем токен
    token = str(AccessToken.for_user(user))

    communicator = WebsocketCommunicator(
        application, f"/ws/chat/{room.id}/?token={token}"
    )
    await communicator.connect()

    # Отправляем сообщение
    await communicator.send_json_to({
        "message": "Hello WebSocket!"
    })

    # Ждем ответа от сервера (может прийти несколько сообщений: статус, chat, и т.д.)
    # Нас интересует сообщение с типом 'chat'
    while True:
        response = await communicator.receive_json_from()
        if response.get("type") == "chat":
            break

    # Проверяем, что сообщение вернулось правильное
    assert response["message"] == "Hello WebSocket!"
    assert response["username"] == "testuser"

    # Проверяем, что сообщение сохранилось в базу
    # assert Message.objects.filter(room=room, author=user, text="Hello WebSocket!").exists()
    message_exists = await database_sync_to_async(
        Message.objects.filter(
            room=room,
            author=user,
            text="Hello WebSocket!"
        ).exists
    )()

    assert message_exists
    await communicator.disconnect()