#!/bin/bash

# 🧪 RunBuddy — Скрипт запуска тестов

set -e

echo "🧪 RunBuddy — Запуск тестов..."
echo ""

# ==================== PYTHON ТЕСТЫ ====================
echo "🐍 Запуск Python тестов..."
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# Проверка наличия pytest
if ! command -v pytest &> /dev/null; then
    echo "⚠️  pytest не установлен. Устанавливаю..."
    pip install pytest pytest-asyncio
fi

# Запуск Python тестов
echo "📋 Запуск тестов для database.py..."
pytest tests/test_database.py -v --tb=short

PYTHON_EXIT=$?

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# ==================== TYPESCRIPT ТЕСТЫ ====================
echo ""
echo "📘 Запуск TypeScript тестов..."
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# Проверка наличия vitest
if ! npm list vitest &> /dev/null; then
    echo "⚠️  vitest не установлен. Устанавливаю..."
    npm install --save-dev vitest @testing-library/react @testing-library/jest-dom jsdom
fi

# Запуск TypeScript тестов
echo "📋 Запуск тестов для data.ts и компонентов..."
npm test

TS_EXIT=$?

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# ==================== РЕЗУЛЬТАТЫ ====================
echo ""
echo "📊 Результаты тестов:"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

if [ $PYTHON_EXIT -eq 0 ]; then
    echo "✅ Python тесты: ПРОЙДЕНЫ"
else
    echo "❌ Python тесты: ОШИБКИ"
fi

if [ $TS_EXIT -eq 0 ]; then
    echo "✅ TypeScript тесты: ПРОЙДЕНЫ"
else
    echo "❌ TypeScript тесты: ОШИБКИ"
fi

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# Возвращаем код ошибки, если хотя бы один тест провалился
if [ $PYTHON_EXIT -ne 0 ] || [ $TS_EXIT -ne 0 ]; then
    exit 1
fi

echo ""
echo "✅ Все тесты пройдены!"
