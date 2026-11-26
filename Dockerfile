FROM python:3.13-slim

# Отключаем создание .pyc файлов и включаем вывод логов
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Устанавливаем системные зависимости для psycopg (Postgres)
RUN apt-get update && apt-get install -y libpq-dev gcc && rm -rf /var/lib/apt/lists/*

# Копируем зависимости
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копируем код проекта
COPY . .

# Запускаем сервер (пока обычный Django, на 2-й неделе поменяем на Daphne)
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]