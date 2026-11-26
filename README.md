# 💬 Mini Chat (Django + WebSocket)

Асинхронный мессенджер с обменом сообщениями в реальном времени.

## 🚀 Стек
- Python 3.13, Django, DRF
- Django Channels (WebSockets), Daphne
- PostgreSQL, Redis
- JWT (simplejwt)
- Docker, pytest, GitHub Actions

## ✨ Функционал
- Регистрация и вход (JWT)
- Создание комнат и чаты
- Обмен сообщениями в реальном времени
- История сообщений
- Онлайн-статус и индикатор «печатает...»
- Удаление своих сообщений

## 🛠 Запуск (Docker)
1. `git clone https://github.com/Alexvargame/mini_chat.git`
2. Создай `.env` (SECRET_KEY, POSTGRES_..., REDIS_URL)
3. `docker compose up --build -d`
4. `docker compose exec web python manage.py migrate`
5. Открой: `http://localhost:8000/api/chat/page/`

## 🧪 Тесты
`docker compose exec web pytest -v`