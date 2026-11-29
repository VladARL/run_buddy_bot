#!/bin/bash

# 🏃‍♂️ RunBuddy — Скрипт быстрого запуска

set -e

# Проверка доступа к Docker-демону
if ! docker info >/dev/null 2>&1; then
    echo "❌ Нет доступа к Docker-демону."
    echo "  1) Убедитесь, что демон запущен: sudo systemctl start docker"
    echo "  2) Добавьте пользователя в группу: sudo usermod -aG docker \$USER"
    echo "  3) Полностью перелогиньтесь (или перезагрузитесь), затем повторите."
    echo "  Быстрая проверка без перелогина: sg docker -c './start.sh'"
    exit 1
fi



echo "🏃‍♂️ RunBuddy — Запуск в Docker..."
echo ""

# ------------------------------------------------------------
# 1. Определение и при необходимости установка Docker Compose
# ------------------------------------------------------------
detect_compose() {
    # Приоритет: docker compose (v2, плагин) -> docker-compose (v1)
    if docker compose version &>/dev/null; then
        COMPOSE_CMD="docker compose"
        echo "✅ Используется Docker Compose (v2, плагин)"
        return 0
    fi

    if command -v docker-compose &>/dev/null; then
        COMPOSE_CMD="docker-compose"
        echo "✅ Используется standalone docker-compose (v1). Рекомендуется перейти на v2."
        return 0
    fi

    # Если ни один не найден — пробуем установить плагин (только Linux)
    echo "⚠️  Docker Compose не найден. Пытаюсь установить плагин..."
    install_compose_plugin || {
        echo "❌ Не удалось установить Docker Compose автоматически."
        echo "📋 Установите вручную: https://docs.docker.com/compose/install/"
        exit 1
    }

    # Повторная проверка после установки
    if docker compose version &>/dev/null; then
        COMPOSE_CMD="docker compose"
        echo "✅ Docker Compose (v2) успешно установлен."
        return 0
    else
        echo "❌ Установка прошла, но 'docker compose' всё ещё недоступен."
        exit 1
    fi
}

install_compose_plugin() {
    # --- Попытка 1: пакетный менеджер (быстро, но требует репозитория Docker) ---
    if [ -f /etc/os-release ]; then
        . /etc/os-release
        case "$ID" in
            ubuntu|debian)
                echo "📦 Пробую установить через apt (docker-compose-plugin)..."
                sudo apt-get update -qq
                # Подавляем вывод ошибки, но запоминаем статус
                if sudo apt-get install -y -qq docker-compose-plugin 2>/dev/null; then
                    echo "✅ Пакет установлен через apt."
                    return 0
                fi
                echo "⚠️  Пакет не найден в apt (репозиторий Docker не подключён)."
                echo "📥 Переключаюсь на загрузку официального бинарника..."
                ;;
            fedora|centos|rhel|rocky|almalinux)
                echo "📦 Пробую установить через dnf/yum (docker-compose-plugin)..."
                if command -v dnf &>/dev/null; then
                    if sudo dnf install -y docker-compose-plugin 2>/dev/null; then
                        return 0
                    fi
                else
                    if sudo yum install -y docker-compose-plugin 2>/dev/null; then
                        return 0
                    fi
                fi
                echo "⚠️  Пакет не найден. Переключаюсь на бинарник..."
                ;;
            *)
                echo "⚠️  Автоматическая установка через пакетный менеджер не поддерживается для $ID."
                echo "📥 Пробую загрузить бинарник..."
                ;;
        esac
    fi

    # --- Попытка 2: загрузка бинарника с GitHub (универсальный fallback) ---
    # Канонический путь, который Docker CLI сканирует для плагинов
    PLUGIN_DIR="/usr/local/lib/docker/cli-plugins"
    # Если нет прав на /usr/local, используем пользовательский каталог
    if [ ! -w "/usr/local" ] && [ ! -w "/usr/local/lib" ]; then
        PLUGIN_DIR="$HOME/.docker/cli-plugins"
    fi
    mkdir -p "$PLUGIN_DIR"

    # Определяем архитектуру
    ARCH=$(uname -m)
    case "$ARCH" in
        x86_64)  COMPOSE_ARCH="x86_64" ;;
        aarch64|arm64) COMPOSE_ARCH="aarch64" ;;
        *) echo "❌ Неподдерживаемая архитектура: $ARCH"; return 1 ;;
    esac

    # Закреплённая версия (можно обновить при необходимости)
    COMPOSE_VERSION="v2.29.7"
    COMPOSE_URL="https://github.com/docker/compose/releases/download/${COMPOSE_VERSION}/docker-compose-linux-${COMPOSE_ARCH}"

    echo "📥 Загрузка Docker Compose ${COMPOSE_VERSION} для ${COMPOSE_ARCH}..."
    echo "   URL: ${COMPOSE_URL}"
    echo "   Куда: ${PLUGIN_DIR}/docker-compose"

    if curl -fsSL "$COMPOSE_URL" -o "${PLUGIN_DIR}/docker-compose"; then
        chmod +x "${PLUGIN_DIR}/docker-compose"
        echo "✅ Бинарник успешно загружен и сделан исполняемым."
        return 0
    else
        echo "❌ Не удалось загрузить бинарник с GitHub."
        return 1
    fi
}


# Вызываем детектор до всех операций с compose
detect_compose
echo ""

# ------------------------------------------------------------
# 2. Проверка .env (без изменений)
# ------------------------------------------------------------
if [ ! -f .env ]; then
    echo "⚠️  Файл .env не найден!"
    echo "📋 Копирую .env.example в .env..."
    cp .env.example .env
    echo ""
    echo "⚠️  ВАЖНО: Отредактируйте .env и укажите ваш BOT_TOKEN!"
    echo "   Получите токен у @BotFather в Telegram"
    echo ""
    read -p "Нажмите Enter после редактирования .env..."
fi

# Проверка наличия BOT_TOKEN
source .env
if [ -z "$BOT_TOKEN" ] || [ "$BOT_TOKEN" = "your_bot_token_here" ]; then
    echo "❌ BOT_TOKEN не указан в .env!"
    echo "📝 Отредактируйте .env и укажите ваш токен"
    exit 1
fi

echo "✅ Конфигурация найдена"
echo ""

# ------------------------------------------------------------
# 3. Все вызовы compose заменены на $COMPOSE_CMD
# ------------------------------------------------------------
echo "🛑 Остановка старых контейнеров..."
$COMPOSE_CMD down 2>/dev/null || true

echo "🔨 Сборка образов..."
$COMPOSE_CMD build

echo ""
echo "🚀 Запуск контейнеров..."
$COMPOSE_CMD up -d

echo ""
echo "✅ RunBuddy запущен!"
echo ""
echo "📊 Статус контейнеров:"
$COMPOSE_CMD ps

echo ""
echo "🌐 Веб-приложение: http://localhost:${WEB_PORT:-3000}"
echo "🤖 Telegram бот: запущен (найдите в Telegram)"
echo "🐘 PostgreSQL: localhost:${POSTGRES_PORT:-5432}"
echo ""
echo "📋 Логи бота: $COMPOSE_CMD logs -f bot"
echo "📋 Логи БД: $COMPOSE_CMD logs -f postgres"
echo ""
echo "🛑 Остановка: $COMPOSE_CMD down"
echo "🗑️  Остановка с удалением данных: $COMPOSE_CMD down -v"