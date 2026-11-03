# 🏃‍♂️ RunBuddy — Найди напарника для бега

Веб-приложение и Telegram-бот для поиска напарника для совместных пробежек.

**Стек:** Python + PostgreSQL (Docker) + React + Tailwind CSS

---

## 🚀 Быстрый запуск (Docker)

### Требования:
- [Docker](https://docs.docker.com/get-docker/) и [Docker Compose](https://docs.docker.com/compose/install/)

### 1. Клонирование и настройка

```bash
# Клонирование проекта
git clone <your-repo-url>
cd runbuddy

# Копирование .env файла
cp .env.example .env
```

### 2. Получение токена бота

1. Откройте [@BotFather](https://t.me/BotFather) в Telegram
2. Отправьте `/newbot`
3. Следуйте инструкциям
4. Скопируйте полученный токен

### 3. Запуск

```bash
# Отредактируйте .env и вставьте ваш BOT_TOKEN
nano .env

# Запуск всех сервисов
docker-compose up -d --build

# Или используйте скрипт
chmod +x start.sh
./start.sh
```

### 4. Проверка

```bash
# Статус контейнеров
docker-compose ps

# Логи бота
docker-compose logs -f bot

# Логи PostgreSQL
docker-compose logs -f postgres
```

**Доступ:**
- 🌐 Веб-приложение: http://localhost:3000
- 🤖 Telegram бот: найдите в Telegram
- 🐘 PostgreSQL: localhost:5432

---

## 📦 Структура Docker-контейнеров

```yaml
services:
  postgres:    # 🐘 PostgreSQL 16 (Alpine)
  bot:         # 🤖 Python Telegram Bot
  web:         # 🌐 React + Nginx
```

### Порты:
| Сервис | Порт | Описание |
|--------|------|----------|
| Web | 3000 | Веб-приложение |
| PostgreSQL | 5432 | База данных |

### Volumes:
- `postgres_data` — персистентное хранилище PostgreSQL

---

## 🗄️ Структура базы данных

### Таблицы:

| Таблица | Описание |
|---------|----------|
| `runners` | Профили бегунов (пол, возраст, город, дистанция, темп) |
| `messages` | Сообщения между напарниками |
| `search_history` | История поисков пользователя |
| `favorites` | Избранные напарники |

### SQL-схема:

```sql
-- Профили бегунов
CREATE TABLE runners (
    id              SERIAL PRIMARY KEY,
    telegram_id     BIGINT UNIQUE NOT NULL,
    username        VARCHAR(255),
    first_name      VARCHAR(255) NOT NULL,
    gender          VARCHAR(10) NOT NULL,
    birth_date      DATE NOT NULL,
    city            VARCHAR(255) NOT NULL,
    distance        VARCHAR(50) NOT NULL,
    pace            VARCHAR(10) NOT NULL,
    created_at      TIMESTAMP DEFAULT NOW()
);

-- Сообщения
CREATE TABLE messages (
    id              SERIAL PRIMARY KEY,
    sender_id       BIGINT REFERENCES runners(telegram_id),
    receiver_id     BIGINT REFERENCES runners(telegram_id),
    text            TEXT NOT NULL,
    created_at      TIMESTAMP DEFAULT NOW()
);

-- История поисков
CREATE TABLE search_history (
    id              SERIAL PRIMARY KEY,
    telegram_id     BIGINT REFERENCES runners(telegram_id),
    gender_filter   VARCHAR(10),
    city_filter     VARCHAR(255),
    distance_filter VARCHAR(50),
    pace_min        VARCHAR(10),
    pace_max        VARCHAR(10),
    results_count   INTEGER,
    created_at      TIMESTAMP DEFAULT NOW()
);

-- Избранные напарники
CREATE TABLE favorites (
    id              SERIAL PRIMARY KEY,
    telegram_id     BIGINT REFERENCES runners(telegram_id),
    favorite_id     BIGINT REFERENCES runners(telegram_id),
    created_at      TIMESTAMP DEFAULT NOW(),
    UNIQUE(telegram_id, favorite_id)
);
```

---

## 🤖 Команды Telegram-бота

| Команда | Описание |
|---------|----------|
| `/start` | Главное меню |
| `/register` | Регистрация (пол, возраст, город, дистанция, темп) |
| `/search` | Поиск напарника с фильтрами |
| `/profile` | Мой профиль |
| `/favorites` | Избранные напарники |
| `/history` | История поисков |
| `/delete` | Удалить свои данные |
| `/help` | Справка |

---

## 🛠️ Управление Docker

### Запуск:
```bash
# Все сервисы
docker-compose up -d

# Только бот и БД (без веб)
docker-compose up -d postgres bot

# Пересборка после изменений
docker-compose up -d --build
```

### Остановка:
```bash
# Остановка контейнеров
docker-compose down

# Остановка с удалением данных
docker-compose down -v
```

### Логи:
```bash
# Все логи
docker-compose logs -f

# Логи конкретного сервиса
docker-compose logs -f bot
docker-compose logs -f postgres
docker-compose logs -f web
```

### Подключение к PostgreSQL:
```bash
# Через psql
docker-compose exec postgres psql -U runbuddy -d runbuddy

# Примеры запросов
SELECT * FROM runners;
SELECT city, COUNT(*) FROM runners GROUP BY city;
```

### Перезапуск:
```bash
# Перезапуск бота
docker-compose restart bot

# Перезапуск всех
docker-compose restart
```

---

## 📊 Примеры SQL-запросов

```sql
-- Поиск напарников из Москвы с темпом 5:00-6:00
SELECT *, EXTRACT(YEAR FROM age(birth_date))::int AS age
FROM runners
WHERE city ILIKE '%москва%'
  AND distance = '10 км'
  AND pace_to_seconds(pace) BETWEEN 300 AND 360;

-- Статистика по городам
SELECT city, COUNT(*) as runners_count
FROM runners
GROUP BY city
ORDER BY runners_count DESC;

-- Топ-5 самых популярных напарников
SELECT r.first_name, COUNT(f.id) as favorites_count
FROM runners r
JOIN favorites f ON r.telegram_id = f.favorite_id
GROUP BY r.telegram_id, r.first_name
ORDER BY favorites_count DESC LIMIT 5;

-- История поисков пользователя
SELECT * FROM search_history
WHERE telegram_id = 123456789
ORDER BY created_at DESC;
```

---

## 📁 Структура проекта

```
runbuddy/
├── docker-compose.yml      # Docker Compose конфигурация
├── Dockerfile              # Dockerfile для бота
├── Dockerfile.web          # Dockerfile для веб-приложения
├── .env.example            # Пример переменных окружения
├── .dockerignore           # Исключения для Docker
├── nginx.conf              # Конфигурация Nginx
├── schema.sql              # SQL-схема PostgreSQL
├── start.sh                # Скрипт запуска
├── stop.sh                 # Скрипт остановки
├── runbuddy_bot.py         # Telegram бот (Python)
├── database.py             # Модуль работы с PostgreSQL
├── requirements.txt        # Python-зависимости
├── README.md               # Документация
└── src/                    # Веб-приложение (React)
    ├── App.tsx
    ├── components/
    ├── data.ts
    └── types.ts
```

---

## 🔧 Ручная установка (без Docker)

### PostgreSQL:
```bash
# Установка PostgreSQL
sudo apt install postgresql

# Создание БД
createdb runbuddy

# Импорт схемы
psql -d runbuddy -f schema.sql
```

### Python бот:
```bash
# Установка зависимостей
pip install -r requirements.txt

# Запуск
export BOT_TOKEN="your_token"
export DATABASE_URL="postgresql://user:pass@localhost:5432/runbuddy"
python runbuddy_bot.py
```

### Веб-приложение:
```bash
# Установка зависимостей
npm install

# Разработка
npm run dev

# Сборка
npm run build
```

---

## 🎯 Возможности

### Telegram-бот:
- ✅ Полная интеграция с PostgreSQL в Docker
- ✅ Асинхронная работа с БД (asyncpg)
- ✅ История поисков
- ✅ Избранные напарники
- ✅ История сообщений
- ✅ Автоматическое создание таблиц

### Веб-приложение:
- ✅ React + TypeScript + Tailwind CSS
- ✅ Адаптивный дизайн
- ✅ Визуализация схемы БД
- ✅ Примеры SQL-запросов

### Docker:
- ✅ PostgreSQL 16 (Alpine)
- ✅ Python 3.11 (Slim)
- ✅ Nginx (Alpine)
- ✅ Health checks
- ✅ Auto-restart
- ✅ Persistent volumes

---

## 🧪 Тестирование

Проект включает комплексные тесты для обеих частей:

### Python тесты (pytest):
```bash
# Установка зависимостей
pip install pytest pytest-asyncio

# Запуск тестов
pytest tests/ -v

# Запуск с покрытием
pytest tests/ --cov=database
```

**Что тестируется:**
- ✅ Утилитарные функции (calculate_age, pace_to_seconds, format_runner_card)
- ✅ Операции с БД (с mock для asyncpg)
- ✅ Сохранение/получение/удаление бегунов
- ✅ Поиск с фильтрами
- ✅ Сообщения и избранное

### TypeScript тесты (vitest):
```bash
# Установка зависимостей
npm install

# Запуск тестов
npx vitest run

# Запуск в watch режиме
npx vitest
```

**Что тестируется:**
- ✅ Утилиты (calculateAge, paceToSeconds)
- ✅ React компоненты (RunnerCard)
- ✅ Отображение данных
- ✅ Обработка событий

### Запуск всех тестов:
```bash
chmod +x run_tests.sh
./run_tests.sh
```

📚 Подробная документация: [TESTING.md](./TESTING.md)

---

## 🐛 Troubleshooting

### Бот не запускается:
```bash
# Проверьте логи
docker-compose logs bot

# Проверьте токен
grep BOT_TOKEN .env
```

### PostgreSQL не доступен:
```bash
# Проверьте статус
docker-compose ps postgres

# Проверьте health
docker-compose exec postgres pg_isready
```

### Порт занят:
```bash
# Измените порт в .env
POSTGRES_PORT=5433
WEB_PORT=3001
```

### Очистка данных:
```bash
# Удалить все данные
docker-compose down -v

# Пересоздать БД
docker-compose up -d postgres
```

---

## 📝 Лицензия

MIT

---

## 🤝 Контакты

Если у вас есть вопросы или предложения, создайте issue в репозитории.

**Happy running! 🏃‍♂️💨**
