#!/bin/bash

# 🧪 RunBuddy — Полная проверка проекта

set -e

echo "🏃‍♂️ RunBuddy — Полная проверка проекта"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Счётчики
TOTAL_CHECKS=0
PASSED_CHECKS=0

check_result() {
    TOTAL_CHECKS=$((TOTAL_CHECKS + 1))
    if [ $1 -eq 0 ]; then
        PASSED_CHECKS=$((PASSED_CHECKS + 1))
        echo "✅ $2"
    else
        echo "❌ $2"
    fi
}

# ==================== 1. ПРОВЕРКА СИНТАКСИСА PYTHON ====================
echo "🐍 Проверка Python файлов..."
python3 check_python.py > /dev/null 2>&1
check_result $? "Python синтаксис"

# ==================== 2. ПРОВЕРКА СБОРКИ TYPESCRIPT ====================
echo ""
echo "📘 Проверка TypeScript сборки..."
npm run build > /dev/null 2>&1
check_result $? "TypeScript сборка"

# ==================== 3. ПРОВЕРКА DOCKER ФАЙЛОВ ====================
echo ""
echo "🐳 Проверка Docker конфигурации..."

if [ -f "docker-compose.yml" ]; then
    check_result 0 "docker-compose.yml существует"
else
    check_result 1 "docker-compose.yml существует"
fi

if [ -f "Dockerfile" ]; then
    check_result 0 "Dockerfile существует"
else
    check_result 1 "Dockerfile существует"
fi

if [ -f "Dockerfile.web" ]; then
    check_result 0 "Dockerfile.web существует"
else
    check_result 1 "Dockerfile.web существует"
fi

# ==================== 4. ПРОВЕРКА ТЕСТОВЫХ ФАЙЛОВ ====================
echo ""
echo "🧪 Проверка тестовых файлов..."

if [ -f "tests/test_database.py" ]; then
    check_result 0 "Python тесты существуют"
else
    check_result 1 "Python тесты существуют"
fi

if [ -f "src/data.test.ts" ]; then
    check_result 0 "TypeScript тесты существуют"
else
    check_result 1 "TypeScript тесты существуют"
fi

if [ -f "src/components/RunnerCard.test.tsx" ]; then
    check_result 0 "React компонент тесты существуют"
else
    check_result 1 "React компонент тесты существуют"
fi

# ==================== 5. ПРОВЕРКА ДОКУМЕНТАЦИИ ====================
echo ""
echo "📚 Проверка документации..."

if [ -f "README.md" ]; then
    check_result 0 "README.md существует"
else
    check_result 1 "README.md существует"
fi

if [ -f "TESTING.md" ]; then
    check_result 0 "TESTING.md существует"
else
    check_result 1 "TESTING.md существует"
fi

# ==================== 6. ПРОВЕРКА СКРИПТОВ ====================
echo ""
echo "🔧 Проверка скриптов..."

scripts=("start.sh" "stop.sh" "run_tests.sh")
for script in "${scripts[@]}"; do
    if [ -f "$script" ]; then
        if [ -x "$script" ]; then
            check_result 0 "$script существует и исполняемый"
        else
            chmod +x "$script"
            check_result 0 "$script существует (сделан исполняемым)"
        fi
    else
        check_result 1 "$script существует"
    fi
done

# ==================== 7. ПРОВЕРКА БАЗЫ ДАННЫХ ====================
echo ""
echo "🗄️  Проверка базы данных..."

if [ -f "schema.sql" ]; then
    check_result 0 "schema.sql существует"
else
    check_result 1 "schema.sql существует"
fi

if [ -f "database.py" ]; then
    check_result 0 "database.py существует"
else
    check_result 1 "database.py существует"
fi

# ==================== 8. ПРОВЕРКА БОТА ====================
echo ""
echo "🤖 Проверка Telegram бота..."

if [ -f "runbuddy_bot.py" ]; then
    check_result 0 "runbuddy_bot.py существует"
else
    check_result 1 "runbuddy_bot.py существует"
fi

if [ -f "requirements.txt" ]; then
    check_result 0 "requirements.txt существует"
else
    check_result 1 "requirements.txt существует"
fi

# ==================== РЕЗУЛЬТАТЫ ====================
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "📊 Результаты проверки:"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Пройдено: $PASSED_CHECKS / $TOTAL_CHECKS"

if [ $PASSED_CHECKS -eq $TOTAL_CHECKS ]; then
    echo ""
    echo "🎉 Все проверки пройдены!"
    echo ""
    echo "📝 Следующие шаги:"
    echo "   1. Установите зависимости: pip install -r requirements.txt"
    echo "   2. Настройте .env: cp .env.example .env"
    echo "   3. Запустите тесты: ./run_tests.sh"
    echo "   4. Запустите проект: ./start.sh"
    exit 0
else
    echo ""
    echo "⚠️  Некоторые проверки не пройдены"
    exit 1
fi
