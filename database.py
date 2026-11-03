"""
🗄️ RunBuddy — Модуль работы с PostgreSQL
"""

import asyncpg
import asyncio
import os
from datetime import datetime, date
from typing import Optional

# Подключение к PostgreSQL
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:postgres@localhost:5432/runbuddy"
)

pool: Optional[asyncpg.Pool] = None


# ==================== УТИЛИТЫ ====================

def calculate_age(birth_date) -> int:
    """Вычисление возраста по дате рождения"""
    if isinstance(birth_date, datetime):
        birth = birth_date
    elif isinstance(birth_date, date):
        birth = datetime.combine(birth_date, datetime.min.time())
    else:
        birth = datetime.strptime(str(birth_date), "%Y-%m-%d")
    
    today = datetime.today()
    age = today.year - birth.year
    if (today.month, today.day) < (birth.month, birth.day):
        age -= 1
    return age


def pace_to_seconds(pace_str: str) -> int:
    """Конвертация темпа (ММ:СС) в секунды"""
    parts = pace_str.split(":")
    if len(parts) != 2:
        raise ValueError(f"Invalid pace format: {pace_str}")
    return int(parts[0]) * 60 + int(parts[1])


def format_runner_card(runner: dict, index: int = None) -> str:
    """Форматирование карточки бегуна для отображения"""
    age = runner.get("age") or calculate_age(runner.get("birth_date", datetime.now()))
    gender_emoji = "🏃‍♂️" if runner["gender"] == "male" else "🏃‍♀️"
    prefix = f"{index}. " if index else ""
    
    return (
        f"{prefix}{gender_emoji} *{runner['first_name']}* ({age} лет)\n"
        f"   📍 {runner['city']} | 🏁 {runner['distance']} | ⚡ {runner['pace']} мин/км"
    )




async def init_db(max_retries: int = 30, delay: float = 2.0):
    """Инициализация пула с ожиданием готовности PostgreSQL."""
    global pool
    for attempt in range(1, max_retries + 1):
        try:
            pool = await asyncpg.create_pool(DATABASE_URL, min_size=2, max_size=10)
            async with pool.acquire() as conn:
                await conn.execute("SELECT 1")
            break
        except (asyncpg.PostgresConnectionError, OSError, ConnectionError) as e:
            if attempt == max_retries:
                raise RuntimeError(f"PostgreSQL недоступен после {max_retries} попыток") from e
            print(f"⏳ PostgreSQL не готов (попытка {attempt}/{max_retries})")
            await asyncio.sleep(delay)

    # Создаём таблицы
    async with pool.acquire() as conn:
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS runners (
                id              SERIAL PRIMARY KEY,
                telegram_id     BIGINT UNIQUE NOT NULL,
                username        VARCHAR(255),
                first_name      VARCHAR(255) NOT NULL,
                gender          VARCHAR(10) NOT NULL CHECK (gender IN ('male', 'female')),
                birth_date      DATE NOT NULL,
                city            VARCHAR(255) NOT NULL,
                distance        VARCHAR(50) NOT NULL,
                pace            VARCHAR(10) NOT NULL,
                created_at      TIMESTAMP DEFAULT NOW(),
                updated_at      TIMESTAMP DEFAULT NOW()
            );

            CREATE TABLE IF NOT EXISTS messages (
                id              SERIAL PRIMARY KEY,
                sender_id       BIGINT NOT NULL REFERENCES runners(telegram_id) ON DELETE CASCADE,
                receiver_id     BIGINT NOT NULL REFERENCES runners(telegram_id) ON DELETE CASCADE,
                text            TEXT NOT NULL,
                created_at      TIMESTAMP DEFAULT NOW()
            );

            CREATE TABLE IF NOT EXISTS search_history (
                id              SERIAL PRIMARY KEY,
                telegram_id     BIGINT NOT NULL REFERENCES runners(telegram_id) ON DELETE CASCADE,
                gender_filter   VARCHAR(10),
                city_filter     VARCHAR(255),
                distance_filter VARCHAR(50),
                pace_min        VARCHAR(10),
                pace_max        VARCHAR(10),
                results_count   INTEGER DEFAULT 0,
                created_at      TIMESTAMP DEFAULT NOW()
            );

            CREATE TABLE IF NOT EXISTS favorites (
                id              SERIAL PRIMARY KEY,
                telegram_id     BIGINT NOT NULL REFERENCES runners(telegram_id) ON DELETE CASCADE,
                favorite_id     BIGINT NOT NULL REFERENCES runners(telegram_id) ON DELETE CASCADE,
                created_at      TIMESTAMP DEFAULT NOW(),
                UNIQUE(telegram_id, favorite_id)
            );

            CREATE INDEX IF NOT EXISTS idx_runners_gender ON runners(gender);
            CREATE INDEX IF NOT EXISTS idx_runners_city ON runners(city);
            CREATE INDEX IF NOT EXISTS idx_runners_distance ON runners(distance);
            CREATE INDEX IF NOT EXISTS idx_messages_sender ON messages(sender_id);
            CREATE INDEX IF NOT EXISTS idx_messages_receiver ON messages(receiver_id);
        """)
    print("✅ База данных инициализирована")


async def close_db():
    """Закрытие пула соединений"""
    global pool
    if pool:
        await pool.close()


# ==================== RUNNERS ====================

async def save_runner(
    telegram_id: int,
    username: str,
    first_name: str,
    gender: str,
    birth_date: str,
    city: str,
    distance: str,
    pace: str,
) -> dict:
    """Сохранение/обновление данных бегуна"""
    async with pool.acquire() as conn:
        row = await conn.fetchrow("""
            INSERT INTO runners (telegram_id, username, first_name, gender, birth_date, city, distance, pace)
            VALUES ($1, $2, $3, $4, $5, $6, $7, $8)
            ON CONFLICT (telegram_id) DO UPDATE SET
                username = EXCLUDED.username,
                first_name = EXCLUDED.first_name,
                gender = EXCLUDED.gender,
                birth_date = EXCLUDED.birth_date,
                city = EXCLUDED.city,
                distance = EXCLUDED.distance,
                pace = EXCLUDED.pace,
                updated_at = NOW()
            RETURNING *
        """, telegram_id, username, first_name, gender,
            datetime.strptime(birth_date, "%Y-%m-%d").date(),
            city, distance, pace)
        return dict(row)


async def get_runner(telegram_id: int) -> Optional[dict]:
    """Получение данных бегуна по telegram_id"""
    async with pool.acquire() as conn:
        row = await conn.fetchrow("""
            SELECT *, EXTRACT(YEAR FROM age(birth_date))::int AS age
            FROM runners
            WHERE telegram_id = $1
        """, telegram_id)
        return dict(row) if row else None


async def delete_runner(telegram_id: int) -> bool:
    """Удаление бегуна"""
    async with pool.acquire() as conn:
        result = await conn.execute(
            "DELETE FROM runners WHERE telegram_id = $1", telegram_id
        )
        return result == "DELETE 1"


async def search_runners(
    exclude_telegram_id: int,
    gender: Optional[str] = None,
    city: Optional[str] = None,
    distance: Optional[str] = None,
    pace_min: Optional[str] = None,
    pace_max: Optional[str] = None,
    age_min: int = 18,
    age_max: int = 80,
    limit: int = 20,
) -> list[dict]:
    """Поиск напарников с фильтрами"""
    query = """
        SELECT *, EXTRACT(YEAR FROM age(birth_date))::int AS age
        FROM runners
        WHERE telegram_id != $1
    """
    params = [exclude_telegram_id]
    param_idx = 2

    if gender and gender != "any":
        query += f" AND gender = ${param_idx}"
        params.append(gender)
        param_idx += 1

    if city:
        query += f" AND LOWER(city) LIKE LOWER(${param_idx})"
        params.append(f"%{city}%")
        param_idx += 1

    if distance:
        query += f" AND distance = ${param_idx}"
        params.append(distance)
        param_idx += 1

    # Фильтр по возрасту
    query += f"""
        AND EXTRACT(YEAR FROM age(birth_date))::int >= ${param_idx}
        AND EXTRACT(YEAR FROM age(birth_date))::int <= ${param_idx + 1}
    """
    params.extend([age_min, age_max])
    param_idx += 2

    # Фильтр по темпу (минимальный — быстрее)
    if pace_min:
        query += f" AND pace_to_seconds(pace) >= pace_to_seconds(${param_idx})"
        params.append(pace_min)
        param_idx += 1

    # Фильтр по темпу (максимальный — медленнее)
    if pace_max:
        query += f" AND pace_to_seconds(pace) <= pace_to_seconds(${param_idx})"
        params.append(pace_max)
        param_idx += 1

    query += f" ORDER BY created_at DESC LIMIT ${param_idx}"
    params.append(limit)

    async with pool.acquire() as conn:
        # Создаём вспомогательную функцию для конвертации темпа
        await conn.execute("""
            CREATE OR REPLACE FUNCTION pace_to_seconds(pace_str TEXT)
            RETURNS INTEGER AS $$
            DECLARE
                parts TEXT[];
            BEGIN
                parts := string_to_array(pace_str, ':');
                RETURN (parts[1]::int * 60) + parts[2]::int;
            END;
            $$ LANGUAGE plpgsql IMMUTABLE;
        """)

        rows = await conn.fetch(query, *params)
        return [dict(r) for r in rows]


async def get_all_runners(exclude_telegram_id: int, limit: int = 50) -> list[dict]:
    """Получить всех бегунов (для отображения по умолчанию)"""
    async with pool.acquire() as conn:
        rows = await conn.fetch("""
            SELECT *, EXTRACT(YEAR FROM age(birth_date))::int AS age
            FROM runners
            WHERE telegram_id != $1
            ORDER BY created_at DESC
            LIMIT $2
        """, exclude_telegram_id, limit)
        return [dict(r) for r in rows]


async def get_runners_count() -> int:
    """Количество зарегистрированных бегунов"""
    async with pool.acquire() as conn:
        return await conn.fetchval("SELECT COUNT(*) FROM runners")


# ==================== MESSAGES ====================

async def save_message(sender_id: int, receiver_id: int, text: str) -> dict:
    """Сохранение сообщения"""
    async with pool.acquire() as conn:
        row = await conn.fetchrow("""
            INSERT INTO messages (sender_id, receiver_id, text)
            VALUES ($1, $2, $3)
            RETURNING *
        """, sender_id, receiver_id, text)
        return dict(row)


async def get_messages(user1_id: int, user2_id: int, limit: int = 50) -> list[dict]:
    """Получение истории сообщений между двумя пользователями"""
    async with pool.acquire() as conn:
        rows = await conn.fetch("""
            SELECT * FROM messages
            WHERE (sender_id = $1 AND receiver_id = $2)
               OR (sender_id = $2 AND receiver_id = $1)
            ORDER BY created_at ASC
            LIMIT $3
        """, user1_id, user2_id, limit)
        return [dict(r) for r in rows]


# ==================== SEARCH HISTORY ====================

async def save_search_history(
    telegram_id: int,
    gender_filter: str,
    city_filter: str,
    distance_filter: str,
    pace_min: str,
    pace_max: str,
    results_count: int,
) -> None:
    """Сохранение истории поиска"""
    async with pool.acquire() as conn:
        await conn.execute("""
            INSERT INTO search_history
                (telegram_id, gender_filter, city_filter, distance_filter, pace_min, pace_max, results_count)
            VALUES ($1, $2, $3, $4, $5, $6, $7)
        """, telegram_id, gender_filter, city_filter, distance_filter,
            pace_min, pace_max, results_count)


async def get_search_history(telegram_id: int, limit: int = 5) -> list[dict]:
    """Получение истории поисков пользователя"""
    async with pool.acquire() as conn:
        rows = await conn.fetch("""
            SELECT * FROM search_history
            WHERE telegram_id = $1
            ORDER BY created_at DESC
            LIMIT $2
        """, telegram_id, limit)
        return [dict(r) for r in rows]


# ==================== FAVORITES ====================

async def add_favorite(telegram_id: int, favorite_id: int) -> bool:
    """Добавить в избранное"""
    async with pool.acquire() as conn:
        try:
            await conn.execute("""
                INSERT INTO favorites (telegram_id, favorite_id)
                VALUES ($1, $2)
                ON CONFLICT (telegram_id, favorite_id) DO NOTHING
            """, telegram_id, favorite_id)
            return True
        except Exception:
            return False


async def remove_favorite(telegram_id: int, favorite_id: int) -> bool:
    """Удалить из избранного"""
    async with pool.acquire() as conn:
        result = await conn.execute("""
            DELETE FROM favorites
            WHERE telegram_id = $1 AND favorite_id = $2
        """, telegram_id, favorite_id)
        return result == "DELETE 1"


async def get_favorites(telegram_id: int) -> list[dict]:
    """Получить список избранных напарников"""
    async with pool.acquire() as conn:
        rows = await conn.fetch("""
            SELECT r.*, EXTRACT(YEAR FROM age(r.birth_date))::int AS age
            FROM runners r
            INNER JOIN favorites f ON r.telegram_id = f.favorite_id
            WHERE f.telegram_id = $1
            ORDER BY f.created_at DESC
        """, telegram_id)
        return [dict(r) for r in rows]


async def is_favorite(telegram_id: int, favorite_id: int) -> bool:
    """Проверить, в избранном ли напарник"""
    async with pool.acquire() as conn:
        count = await conn.fetchval("""
            SELECT COUNT(*) FROM favorites
            WHERE telegram_id = $1 AND favorite_id = $2
        """, telegram_id, favorite_id)
        return count > 0
