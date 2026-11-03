#!/bin/bash

# 📘 Запуск TypeScript тестов

echo "📘 Запуск TypeScript тестов..."
echo ""

# Запуск vitest
npx vitest run

exit $?
