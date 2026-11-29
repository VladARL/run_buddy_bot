# 🧪 Тестирование RunBuddy

## Обзор

Проект включает комплексные тесты для обеих частей:
- **Python** (Telegram бот + PostgreSQL) — pytest
- **TypeScript** (React веб-приложение) — vitest

---

## 🐍 Python тесты

### Структура тестов:

```
tests/
├── __init__.py
├── conftest.py              # Конфигурация pytest
└── test_database.py         # Тесты для database.py
    ├── TestCalculateAge     # Тесты вычисления возраста
    ├── TestPaceToSeconds    # Тесты конвертации темпа
    ├── TestFormatRunnerCard # Тесты форматирования карточек
    └── TestDatabaseOperations # Тесты операций с БД (mock)
```

### Запуск Python тестов:

```bash
# Установка зависимостей
pip install pytest pytest-asyncio

# Запуск всех тестов
pytest tests/ -v

# Запуск с покрытием
pytest tests/ --cov=database --cov-report=term-missing

# Запуск конкретного теста
pytest tests/test_database.py::TestCalculateAge -v
```

### Что тестируется:

#### 1. Утилитарные функции:
- `calculate_age()` — вычисление возраста из даты рождения
- `pace_to_seconds()` — конвертация темпа (ММ:СС) в секунды
- `format_runner_card()` — форматирование карточки бегуна

#### 2. Операции с БД (с mock):
- `save_runner()` — сохранение бегуна
- `get_runner()` — получение бегуна
- `delete_runner()` — удаление бегуна
- `search_runners()` — поиск с фильтрами
- `save_message()` — сохранение сообщения
- `get_messages()` — получение истории сообщений
- `add_favorite()` — добавление в избранное
- `is_favorite()` — проверка избранного
- `get_runners_count()` — подсчёт бегунов

### Пример вывода:

```
tests/test_database.py::TestCalculateAge::test_calculate_age_from_datetime PASSED
tests/test_database.py::TestCalculateAge::test_calculate_age_from_date PASSED
tests/test_database.py::TestPaceToSeconds::test_pace_to_seconds_standard PASSED
tests/test_database.py::TestPaceToSeconds::test_pace_to_seconds_fast PASSED
tests/test_database.py::TestDatabaseOperations::test_save_runner PASSED
...
======================== 25 passed in 0.5s =========================
```

---

## 📘 TypeScript тесты

### Структура тестов:

```
src/
├── data.test.ts                    # Тесты для data.ts
└── components/
    └── RunnerCard.test.tsx         # Тесты для RunnerCard
```

### Запуск TypeScript тестов:

```bash
# Установка зависимостей (уже в package.json)
npm install

# Запуск всех тестов
npx vitest run

# Запуск в watch режиме
npx vitest

# Запуск с покрытием
npx vitest run --coverage

# Запуск конкретного теста
npx vitest run src/data.test.ts
```

### Что тестируется:

#### 1. Утилиты (data.test.ts):
- `calculateAge()` — вычисление возраста
- `paceToSeconds()` — конвертация темпа

#### 2. Компоненты (RunnerCard.test.tsx):
- Отображение имени бегуна
- Отображение города, дистанции, темпа
- Отображение возраста
- Отображение аватара (мужской/женский)
- Кнопка "Написать" и обработка клика

### Пример вывода:

```
✓ src/data.test.ts (8)
  ✓ calculateAge (3)
    ✓ должен корректно вычислять возраст
    ✓ должен возвращать правильный возраст для известного года
    ✓ должен учитывать, был ли день рождения в этом году
  ✓ paceToSeconds (5)
    ✓ должен конвертировать темп 5:30 в секунды
    ✓ должен конвертировать темп 6:00 в секунды
    ...

✓ src/components/RunnerCard.test.tsx (9)
  ✓ должен отображать имя бегуна
  ✓ должен отображать город
  ✓ должен отображать дистанцию
  ...

Test Files  2 passed (2)
Tests  17 passed (17)
```

---

## 🚀 Запуск всех тестов

### Автоматический запуск:

```bash
# Запуск всех тестов (Python + TypeScript)
chmod +x run_tests.sh
./run_tests.sh
```

### Ручной запуск:

```bash
# 1. Python тесты
pip install pytest pytest-asyncio
pytest tests/ -v

# 2. TypeScript тесты
npm install
npx vitest run
```

---

## 📊 Покрытие кода

### Python:

```bash
# Установка плагина
pip install pytest-cov

# Запуск с покрытием
pytest tests/ --cov=database --cov-report=html

# Открыть отчёт
open htmlcov/index.html
```

### TypeScript:

```bash
# Установка плагина
npm install --save-dev @vitest/coverage-v8

# Запуск с покрытием
npx vitest run --coverage

# Открыть отчёт
open coverage/index.html
```

---

## 🐛 Отладка тестов

### Python:

```bash
# Подробный вывод
pytest tests/ -v -s

# Остановка на первой ошибке
pytest tests/ -x

# Запуск только упавших тестов
pytest tests/ --lf

# Отладка с pdb
pytest tests/ --pdb
```

### TypeScript:

```bash
# Подробный вывод
npx vitest run --reporter=verbose

# Только упавшие тесты
npx vitest run --changed

# Отладка в браузере
npx vitest --ui
```

---

## 📝 Написание новых тестов

### Python тест:

```python
# tests/test_example.py
import pytest
from database import my_function

class TestMyFunction:
    def test_basic_case(self):
        result = my_function("input")
        assert result == "expected"
    
    @pytest.mark.asyncio
    async def test_async_function(self):
        result = await my_async_function()
        assert result is not None
```

### TypeScript тест:

```typescript
// src/example.test.ts
import { describe, it, expect } from 'vitest'
import { myFunction } from './example'

describe('myFunction', () => {
  it('должен работать корректно', () => {
    const result = myFunction('input')
    expect(result).toBe('expected')
  })
})
```

---

## ✅ Чек-лист перед коммитом

- [ ] Python тесты проходят: `pytest tests/ -v`
- [ ] TypeScript тесты проходят: `npx vitest run`
- [ ] Нет ошибок линтера
- [ ] Проект собирается: `npm run build`
- [ ] Docker образы собираются: `docker-compose build`

---

## 🎯 Цели тестирования

1. **Unit тесты** — проверка отдельных функций
2. **Integration тесты** — проверка взаимодействия компонентов
3. **Mock тесты** — тестирование с фейковой БД
4. **Component тесты** — тестирование React компонентов

---

**Happy testing! 🧪✨**
