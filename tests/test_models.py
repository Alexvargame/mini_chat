import pytest
from django.contrib.auth.models import User
from chat.models import Room, RoomMember, Message


@pytest.mark.django_db
def test_create_room():
    """
    Проверяем, что комната создается и сохраняется в базе.
    """
    user = User.objects.create_user(username='alex', password='password123')
    room = Room.objects.create(name='General', created_by=user)

    # Проверяем, что данные сохранились
    assert room.name == 'General'
    assert room.created_by == user
    assert str(room) == f"General: {user.username}"


@pytest.mark.django_db
def test_signal_adds_creator_to_members():
    """
    Проверяем сигнал: когда создается комната, ее создатель автоматически
    становится участником (запись в RoomMember).
    """
    user = User.objects.create_user(username='alex', password='password123')
    room = Room.objects.create(name='General', created_by=user)

    # Ищем запись в участниках
    member = RoomMember.objects.filter(room=room, user=user).first()

    assert member is not None  # Убеждаемся, что запись есть
    assert member.user.username == 'alex'


@pytest.mark.django_db
def test_create_message():
    """
    Проверяем, что сообщение привязывается к комнате и автору.
    """
    user = User.objects.create_user(username='alex', password='password123')
    room = Room.objects.create(name='General', created_by=user)

    message = Message.objects.create(room=room, author=user, text='Привет!')

    assert message.text == 'Привет!'
    assert message.author == user
    assert message.room == room
    assert str(message) == f"alex: Привет!"