import os
from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mini_chat.settings')

application = get_asgi_application() # Оставляем как было

# Добавляем Channels
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack
from chat.middleware import JwtAuthMiddleware
import chat.routing

# Переопределяем application для WebSocket
application = ProtocolTypeRouter({
    "http": application,  # <-- вот сюда передаем ту самую переменную
    "websocket": JwtAuthMiddleware(
        URLRouter(
            chat.routing.websocket_urlpatterns
        )
    ),
})











