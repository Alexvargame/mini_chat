import pytest
from rest_framework.test import APIClient
from django.contrib.auth.models import User
from chat.models import Room, Message


@pytest.fixture
def api_client():
    """Создает тестовый клиент для запросов к API."""
    return APIClient()


@pytest.fixture
def user(db):
    """Создает тестового пользователя."""
    return User.objects.create_user(username='testuser', password='testpass')


@pytest.fixture
def auth_client(api_client, user):
    """Клиент, который уже авторизован (имеет JWT-токен)."""
    response = api_client.post('/api/token/', {'username': 'testuser', 'password': 'testpass'})
    token = response.data['access']
    api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
    return api_client


@pytest.mark.django_db
def test_create_room_unauthorized(api_client):
    """Проверяем, что без токена комнату создать нельзя."""
    response = api_client.post('/api/chat/rooms/', {'name': 'Secret Room'})
    assert response.status_code == 401  # Unauthorized


@pytest.mark.django_db
def test_create_room_authorized(auth_client):
    """Проверяем, что с токеном комната создается."""
    response = auth_client.post('/api/chat/rooms/', {'name': 'New Room'})
    assert response.status_code == 201  # Created
    assert response.data['data']['name'] == 'New Room'


@pytest.mark.django_db
def test_get_rooms(auth_client, user):
    """Проверяем получение списка комнат."""
    Room.objects.create(name='Room 1', created_by=user)
    Room.objects.create(name='Room 2', created_by=user)

    response = auth_client.get('/api/chat/rooms/')
    assert response.status_code == 200
    assert len(response.data['data']) == 2


@pytest.mark.django_db
def test_get_messages(auth_client, user):
    """Проверяем получение истории сообщений для комнаты."""
    room = Room.objects.create(name='Test Room', created_by=user)
    Message.objects.create(room=room, author=user, text='Hello')
    Message.objects.create(room=room, author=user, text='World')

    response = auth_client.get(f'/api/chat/rooms/messages/?room={room.id}')
    assert response.status_code == 200
    assert len(response.data['data']) == 2
    assert response.data['data'][0]['text'] == 'Hello'


@pytest.mark.django_db
def test_delete_own_message(auth_client, user):
    """Проверяем, что автор может удалить свое сообщение."""
    room = Room.objects.create(name='Test Room', created_by=user)
    message = Message.objects.create(room=room, author=user, text='To be deleted')

    response = auth_client.delete(f'/api/chat/messages/{message.id}/delete/')
    assert response.status_code == 204  # No Content
    assert Message.objects.filter(id=message.id).count() == 0  # Сообщение удалено из базы


@pytest.mark.django_db
def test_delete_other_message_forbidden(api_client, user):
    """Проверяем, что чужое сообщение удалить нельзя."""
    other_user = User.objects.create_user(username='other', password='password123')
    room = Room.objects.create(name='Test Room', created_by=user)
    message = Message.objects.create(room=room, author=other_user, text='Not yours')

    # Авторизуемся как 'user'
    response = api_client.post('/api/token/', {'username': 'testuser', 'password': 'testpass'})
    token = response.data['access']
    api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')

    response = api_client.delete(f'/api/chat/messages/{message.id}/delete/')
    assert response.status_code == 403  # Forbidden
    assert Message.objects.filter(id=message.id).count() == 1  # Сообщение осталось