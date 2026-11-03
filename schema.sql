-- ============================================
-- 🏃‍♂️ RunBuddy — Схема базы данных PostgreSQL
-- ============================================

-- Таблица пользователей (бегунов)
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

-- Таблица сообщений (чат между напарниками)
CREATE TABLE IF NOT EXISTS messages (
    id              SERIAL PRIMARY KEY,
    sender_id       BIGINT NOT NULL REFERENCES runners(telegram_id) ON DELETE CASCADE,
    receiver_id     BIGINT NOT NULL REFERENCES runners(telegram_id) ON DELETE CASCADE,
    text            TEXT NOT NULL,
    created_at      TIMESTAMP DEFAULT NOW()
);

-- Таблица запросов на поиск (история поисков)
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

-- Таблица лайков/избранных напарников
CREATE TABLE IF NOT EXISTS favorites (
    id              SERIAL PRIMARY KEY,
    telegram_id     BIGINT NOT NULL REFERENCES runners(telegram_id) ON DELETE CASCADE,
    favorite_id     BIGINT NOT NULL REFERENCES runners(telegram_id) ON DELETE CASCADE,
    created_at      TIMESTAMP DEFAULT NOW(),
    UNIQUE(telegram_id, favorite_id)
);

-- Индексы для быстрого поиска
CREATE INDEX IF NOT EXISTS idx_runners_gender ON runners(gender);
CREATE INDEX IF NOT EXISTS idx_runners_city ON runners(city);
CREATE INDEX IF NOT EXISTS idx_runners_distance ON runners(distance);
CREATE INDEX IF NOT EXISTS idx_runners_birth_date ON runners(birth_date);
CREATE INDEX IF NOT EXISTS idx_messages_sender ON messages(sender_id);
CREATE INDEX IF NOT EXISTS idx_messages_receiver ON messages(receiver_id);
CREATE INDEX IF NOT EXISTS idx_search_history_telegram ON search_history(telegram_id);
CREATE INDEX IF NOT EXISTS idx_favorites_telegram ON favorites(telegram_id);

-- Функция для вычисления возраста
CREATE OR REPLACE FUNCTION calculate_age(birth_date_val DATE)
RETURNS INTEGER AS $$
BEGIN
    RETURN EXTRACT(YEAR FROM age(birth_date_val));
END;
$$ LANGUAGE plpgsql IMMUTABLE;

-- Представление для удобного поиска напарников
CREATE OR REPLACE VIEW v_runner_profiles AS
SELECT
    id,
    telegram_id,
    username,
    first_name,
    gender,
    birth_date,
    calculate_age(birth_date) AS age,
    city,
    distance,
    pace,
    created_at
FROM runners;
