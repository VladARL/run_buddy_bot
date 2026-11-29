#!/bin/bash

# 🛑 RunBuddy — Скрипт остановки

echo "🛑 Остановка RunBuddy..."
echo ""

docker-compose down

echo ""
echo "✅ Все контейнеры остановлены"
echo ""
echo "💾 Данные PostgreSQL сохранены в Docker volume"
echo "🗑️  Для полного удаления данных: docker compose down -v"
