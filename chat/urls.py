
from django.urls import path, include
from .views import *

urlpatterns = [
    path('registration/', RegisterView.as_view(), name='registration'),
    path('rooms/', RoomView.as_view(), name='rooms'),
    path('rooms/messages/', MessageView.as_view(), name='message'),
    path('page/', chat_page, name='chat_page'),
    path('messages/<int:message_id>/delete/', MessageDeleteAPIView.as_view(), name='message_delete'),
    path('users/me/', CurrentUserAPIView.as_view(), name='current_user'),

]
