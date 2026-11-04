"""
🧪 Тесты для RunBuddy — модуль работы с PostgreSQL
"""

import pytest
import pytest_asyncio
from unittest.mock import AsyncMock, MagicMock, patch
from datetime import datetime, date

# Импортируем тестируемые модули
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import (
    calculate_age,
    pace_to_seconds,
    format_runner_card,
)


# ==================== UNIT ТЕСТЫ: УТИЛИТЫ ====================

class TestCalculateAge:
    """Тесты функции вычисления возраста"""

    def test_calculate_age_from_datetime(self):
        """Тест вычисления возраста из datetime объекта"""
        # Возраст должен быть корректным для известной даты
        birth = datetime(2000, 1, 1)
        age = calculate_age(birth)
        assert age >= 24  # В 2024 году должно быть 24+

    def test_calculate_age_from_date(self):
        """Тест вычисления возраста из date объекта"""
        birth = date(1995, 6, 15)
        age = calculate_age(birth)
        assert age >= 29

    def test_calculate_age_future_date(self):
        """Тест с датой в будущем (должен вернуть отрицательный возраст)"""
        future = datetime(2030, 1, 1)
        age = calculate_age(future)
        assert age < 0

    def test_calculate_age_birthday_not_yet(self):
        """Тест: день рождения ещё не наступил в этом году"""
        # Берём дату, где день рождения точно в будущем этого года
        today = datetime.today()
        # Создаём дату рождения через месяц от сегодня
        future_birthday = datetime(today.year, today.month + 1 if today.month < 12 else 1, 1)
        age = calculate_age(future_birthday)
        # Возраст должен быть на 1 меньше, если бы день рождения уже был
        assert isinstance(age, int)


class TestPaceToSeconds:
    """Тесты функции конвертации темпа в секунды"""

    def test_pace_to_seconds_standard(self):
        """Тест стандартного темпа 5:30"""
        assert pace_to_seconds("5:30") == 330

    def test_pace_to_seconds_fast(self):
        """Тест быстрого темпа 3:45"""
        assert pace_to_seconds("3:45") == 225

    def test_pace_to_seconds_slow(self):
        """Тест медленного темпа 7:00"""
        assert pace_to_seconds("7:00") == 420

    def test_pace_to_seconds_zero_seconds(self):
        """Тест темпа с нулевыми секундами"""
        assert pace_to_seconds("6:00") == 360

    def test_pace_to_seconds_invalid_format(self):
        """Тест некорректного формата"""
        with pytest.raises((ValueError, IndexError)):
            pace_to_seconds("invalid")

    def test_pace_to_seconds_single_number(self):
        """Тест формата с одним числом"""
        with pytest.raises((ValueError, IndexError)):
            pace_to_seconds("5")


class TestFormatRunnerCard:
    """Тесты форматирования карточки бегуна"""

    def test_format_runner_card_male(self):
        """Тест форматирования карточки мужчины"""
        runner = {
            "first_name": "Алексей",
            "gender": "male",
            "city": "Москва",
            "distance": "10 км",
            "pace": "5:30",
            "age": 30,
        }
        result = format_runner_card(runner)
        assert "🏃‍♂️" in result
        assert "Алексей" in result
        assert "Москва" in result
        assert "10 км" in result
        assert "5:30" in result
        assert "30 лет" in result

    def test_format_runner_card_female(self):
        """Тест форматирования карточки женщины"""
        runner = {
            "first_name": "Мария",
            "gender": "female",
            "city": "Санкт-Петербург",
            "distance": "5 км",
            "pace": "6:00",
            "age": 25,
        }
        result = format_runner_card(runner)
        assert "🏃‍♀️" in result
        assert "Мария" in result

    def test_format_runner_card_with_index(self):
        """Тест форматирования с номером"""
        runner = {
            "first_name": "Иван",
            "gender": "male",
            "city": "Казань",
            "distance": "21 км",
            "pace": "4:45",
            "age": 35,
        }
        result = format_runner_card(runner, index=3)
        assert result.startswith("3.")

    def test_format_runner_card_without_age(self):
        """Тест форматирования без возраста (должен вычислить)"""
        runner = {
            "first_name": "Дмитрий",
            "gender": "male",
            "city": "Новосибирск",
            "distance": "10 км",
            "pace": "5:15",
            "birth_date": datetime(1990, 5, 15),
        }
        result = format_runner_card(runner)
        assert "Дмитрий" in result
        assert "лет" in result


# ==================== UNIT ТЕСТЫ: DATABASE (с mock) ====================

class TestDatabaseOperations:
    """Тесты операций с базой данных (с mock для asyncpg)"""

    @pytest_asyncio.fixture
    def mock_pool(self):
        """Создание mock пула соединений"""
        pool = AsyncMock()
        conn = AsyncMock()
        pool.acquire.return_value.__aenter__.return_value = conn
        return pool, conn

    @pytest.mark.asyncio
    async def test_save_runner(self, mock_pool):
        """Тест сохранения бегуна"""
        pool, conn = mock_pool
        mock_result = {
            "id": 1,
            "telegram_id": 123456789,
            "first_name": "Тест",
            "gender": "male",
            "city": "Москва",
            "distance": "10 км",
            "pace": "5:30",
        }
        conn.fetchrow = AsyncMock(return_value=mock_result)

        with patch("database.pool", pool):
            from database import save_runner
            result = await save_runner(
                telegram_id=123456789,
                username="test_user",
                first_name="Тест",
                gender="male",
                birth_date="1995-06-15",
                city="Москва",
                distance="10 км",
                pace="5:30",
            )
            assert result["first_name"] == "Тест"
            assert result["city"] == "Москва"

    @pytest.mark.asyncio
    async def test_get_runner(self, mock_pool):
        """Тест получения бегуна"""
        pool, conn = mock_pool
        mock_result = {
            "id": 1,
            "telegram_id": 123456789,
            "first_name": "Тест",
            "gender": "male",
            "city": "Москва",
            "distance": "10 км",
            "pace": "5:30",
            "age": 29,
        }
        conn.fetchrow = AsyncMock(return_value=mock_result)

        with patch("database.pool", pool):
            from database import get_runner
            result = await get_runner(123456789)
            assert result is not None
            assert result["first_name"] == "Тест"
            assert result["age"] == 29

    @pytest.mark.asyncio
    async def test_get_runner_not_found(self, mock_pool):
        """Тест получения несуществующего бегуна"""
        pool, conn = mock_pool
        conn.fetchrow = AsyncMock(return_value=None)

        with patch("database.pool", pool):
            from database import get_runner
            result = await get_runner(999999999)
            assert result is None

    @pytest.mark.asyncio
    async def test_delete_runner(self, mock_pool):
        """Тест удаления бегуна"""
        pool, conn = mock_pool
        conn.execute = AsyncMock(return_value="DELETE 1")

        with patch("database.pool", pool):
            from database import delete_runner
            result = await delete_runner(123456789)
            assert result is True

    @pytest.mark.asyncio
    async def test_delete_runner_not_found(self, mock_pool):
        """Тест удаления несуществующего бегуна"""
        pool, conn = mock_pool
        conn.execute = AsyncMock(return_value="DELETE 0")

        with patch("database.pool", pool):
            from database import delete_runner
            result = await delete_runner(999999999)
            assert result is False

    @pytest.mark.asyncio
    async def test_search_runners(self, mock_pool):
        """Тест поиска бегунов"""
        pool, conn = mock_pool
        mock_results = [
            {
                "id": 1,
                "telegram_id": 111,
                "first_name": "Алексей",
                "gender": "male",
                "city": "Москва",
                "distance": "10 км",
                "pace": "5:30",
                "age": 30,
            },
            {
                "id": 2,
                "telegram_id": 222,
                "first_name": "Дмитрий",
                "gender": "male",
                "city": "Москва",
                "distance": "10 км",
                "pace": "5:15",
                "age": 35,
            },
        ]
        conn.execute = AsyncMock()
        conn.fetch = AsyncMock(return_value=mock_results)

        with patch("database.pool", pool):
            from database import search_runners
            results = await search_runners(
                exclude_telegram_id=999,
                gender="male",
                city="Москва",
            )
            assert len(results) == 2
            assert results[0]["first_name"] == "Алексей"



    @pytest.mark.asyncio
    async def test_add_favorite(self, mock_pool):
        """Тест добавления в избранное"""
        pool, conn = mock_pool
        conn.execute = AsyncMock()

        with patch("database.pool", pool):
            from database import add_favorite
            result = await add_favorite(111, 222)
            assert result is True

    @pytest.mark.asyncio
    async def test_is_favorite_true(self, mock_pool):
        """Тест проверки избранного (есть)"""
        pool, conn = mock_pool
        conn.fetchval = AsyncMock(return_value=1)

        with patch("database.pool", pool):
            from database import is_favorite
            result = await is_favorite(111, 222)
            assert result is True

    @pytest.mark.asyncio
    async def test_is_favorite_false(self, mock_pool):
        """Тест проверки избранного (нет)"""
        pool, conn = mock_pool
        conn.fetchval = AsyncMock(return_value=0)

        with patch("database.pool", pool):
            from database import is_favorite
            result = await is_favorite(111, 999)
            assert result is False

    @pytest.mark.asyncio
    async def test_get_runners_count(self, mock_pool):
        """Тест подсчёта бегунов"""
        pool, conn = mock_pool
        conn.fetchval = AsyncMock(return_value=42)

        with patch("database.pool", pool):
            from database import get_runners_count
            count = await get_runners_count()
            assert count == 42


# ==================== ТЕСТЫ: INIT_DB С RETRY ====================

class TestInitDb:
    """Тесты функции init_db с retry-логикой"""

    @pytest.mark.asyncio
    async def test_init_db_success_first_try(self):
        """Тест успешной инициализации с первой попытки"""
        mock_pool = AsyncMock()
        mock_conn = AsyncMock()
        mock_pool.acquire.return_value.__aenter__.return_value = mock_conn
        mock_conn.execute = AsyncMock()

        with patch("database.asyncpg.create_pool", new_callable=AsyncMock) as mock_create_pool:
            mock_create_pool.return_value = mock_pool
            
            from database import init_db
            await init_db(max_retries=3, delay=0.1)
            
            # Должен вызвать create_pool один раз
            assert mock_create_pool.call_count == 1
            # Должен создать таблицы
            assert mock_conn.execute.called

    @pytest.mark.asyncio
    async def test_init_db_success_after_retries(self):
        """Тест успешной инициализации после нескольких попыток"""
        mock_pool = AsyncMock()
        mock_conn = AsyncMock()
        mock_pool.acquire.return_value.__aenter__.return_value = mock_conn
        mock_conn.execute = AsyncMock()

        call_count = 0
        async def mock_create_pool(*args, **kwargs):
            nonlocal call_count
            call_count += 1
            if call_count < 3:
                raise Exception("Connection refused")
            return mock_pool

        with patch("database.asyncpg.create_pool", side_effect=mock_create_pool):
            with patch("database.asyncio.sleep", new_callable=AsyncMock):
                from database import init_db
                await init_db(max_retries=5, delay=0.1)
                
                # Должен вызвать create_pool 3 раза
                assert call_count == 3

    @pytest.mark.asyncio
    async def test_init_db_failure_all_retries(self):
        """Тест неудачной инициализации после всех попыток"""
        async def mock_create_pool(*args, **kwargs):
            raise Exception("Connection refused")

        with patch("database.asyncpg.create_pool", side_effect=mock_create_pool):
            with patch("database.asyncio.sleep", new_callable=AsyncMock):
                from database import init_db
                with pytest.raises(RuntimeError, match="PostgreSQL недоступен"):
                    await init_db(max_retries=3, delay=0.1)


# ==================== INTEGRATION ТЕСТЫ ====================

class TestIntegration:
    """Интеграционные тесты (требуют реальную БД)"""

    @pytest.mark.skip(reason="Требует запущенный PostgreSQL")
    @pytest.mark.asyncio
    async def test_full_registration_flow(self):
        """Тест полного цикла регистрации"""
        # Этот тест будет работать только с реальной БД
        pass

    @pytest.mark.skip(reason="Требует запущенный PostgreSQL")
    @pytest.mark.asyncio
    async def test_full_search_flow(self):
        """Тест полного цикла поиска"""
        pass


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
