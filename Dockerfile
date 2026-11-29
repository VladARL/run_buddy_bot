# 🐍 Python Telegram Bot
FROM python:3.11-slim

WORKDIR /app

# Установка зависимостей системы
RUN apt-get update && apt-get install -y \
    gcc \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Копирование зависимостей
COPY requirements.txt .

# Установка Python-зависимостей
RUN pip install --no-cache-dir -r requirements.txt

# Копирование кода
COPY runbuddy_bot.py .
COPY database.py .

# Запуск бота
CMD ["python", "-u", "runbuddy_bot.py"]
