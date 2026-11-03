export default function DockerGuide() {
  return (
    <div className="space-y-6">
      {/* Docker Compose */}
      <div className="bg-white rounded-2xl shadow-lg p-6">
        <h3 className="text-xl font-bold text-gray-800 mb-4 flex items-center gap-2">
          🐳 Docker Compose
        </h3>
        <p className="text-gray-500 mb-4">
          Все сервисы запускаются одним командой через Docker Compose
        </p>

        <div className="bg-gray-900 rounded-xl p-4 overflow-x-auto mb-4">
          <pre className="text-green-400 text-sm font-mono whitespace-pre-wrap">
{`# docker-compose.yml
version: '3.9'

services:
  postgres:
    image: postgres:16-alpine
    container_name: runbuddy_postgres
    environment:
      POSTGRES_USER: runbuddy
      POSTGRES_PASSWORD: runbuddy_pass
      POSTGRES_DB: runbuddy
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./schema.sql:/docker-entrypoint-initdb.d/01-schema.sql
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U runbuddy"]
      interval: 5s
      timeout: 5s
      retries: 5

  bot:
    build: .
    container_name: runbuddy_bot
    depends_on:
      postgres:
        condition: service_healthy
    environment:
      BOT_TOKEN: \${BOT_TOKEN}
      DATABASE_URL: postgresql://runbuddy:runbuddy_pass@postgres:5432/runbuddy

  web:
    build:
      context: .
      dockerfile: Dockerfile.web
    container_name: runbuddy_web
    ports:
      - "3000:80"

volumes:
  postgres_data:`}
          </pre>
        </div>
      </div>

      {/* Architecture */}
      <div className="bg-white rounded-2xl shadow-lg p-6">
        <h3 className="text-xl font-bold text-gray-800 mb-4 flex items-center gap-2">
          🏗️ Архитектура
        </h3>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="border-2 border-blue-200 rounded-xl p-4 text-center">
            <span className="text-4xl block mb-2">🌐</span>
            <h4 className="font-bold text-blue-800 mb-1">Web Container</h4>
            <p className="text-xs text-gray-500 mb-2">React + Nginx</p>
            <div className="bg-blue-50 rounded-lg p-2 text-xs font-mono">
              <div>Port: 3000</div>
              <div>Image: node:20-alpine → nginx:alpine</div>
            </div>
          </div>

          <div className="border-2 border-green-200 rounded-xl p-4 text-center">
            <span className="text-4xl block mb-2">🤖</span>
            <h4 className="font-bold text-green-800 mb-1">Bot Container</h4>
            <p className="text-xs text-gray-500 mb-2">Python Telegram Bot</p>
            <div className="bg-green-50 rounded-lg p-2 text-xs font-mono">
              <div>Image: python:3.11-slim</div>
              <div>Depends: postgres</div>
            </div>
          </div>

          <div className="border-2 border-purple-200 rounded-xl p-4 text-center">
            <span className="text-4xl block mb-2">🐘</span>
            <h4 className="font-bold text-purple-800 mb-1">PostgreSQL</h4>
            <p className="text-xs text-gray-500 mb-2">Database</p>
            <div className="bg-purple-50 rounded-lg p-2 text-xs font-mono">
              <div>Port: 5432</div>
              <div>Image: postgres:16-alpine</div>
            </div>
          </div>
        </div>

        {/* Connection diagram */}
        <div className="mt-6 bg-gray-50 rounded-xl p-4">
          <div className="flex items-center justify-center gap-2 text-sm">
            <span className="bg-blue-100 px-3 py-1 rounded-lg">Web</span>
            <span className="text-gray-400">→</span>
            <span className="bg-green-100 px-3 py-1 rounded-lg">Bot</span>
            <span className="text-gray-400">→</span>
            <span className="bg-purple-100 px-3 py-1 rounded-lg">PostgreSQL</span>
          </div>
          <p className="text-center text-xs text-gray-500 mt-2">
            Все контейнеры в одной Docker-сети
          </p>
        </div>
      </div>

      {/* Quick Start */}
      <div className="bg-white rounded-2xl shadow-lg p-6">
        <h3 className="text-xl font-bold text-gray-800 mb-4 flex items-center gap-2">
          ⚡ Быстрый старт
        </h3>

        <div className="space-y-3">
          <div className="flex gap-3">
            <span className="flex-shrink-0 w-8 h-8 bg-blue-100 text-blue-700 rounded-full flex items-center justify-center font-bold text-sm">1</span>
            <div className="flex-1">
              <p className="font-medium text-gray-700">Клонируйте проект</p>
              <div className="bg-gray-900 rounded-lg p-2 mt-1">
                <code className="text-green-400 text-xs font-mono">git clone &lt;repo-url&gt; && cd runbuddy</code>
              </div>
            </div>
          </div>

          <div className="flex gap-3">
            <span className="flex-shrink-0 w-8 h-8 bg-blue-100 text-blue-700 rounded-full flex items-center justify-center font-bold text-sm">2</span>
            <div className="flex-1">
              <p className="font-medium text-gray-700">Настройте .env</p>
              <div className="bg-gray-900 rounded-lg p-2 mt-1">
                <code className="text-green-400 text-xs font-mono">cp .env.example .env && nano .env</code>
              </div>
            </div>
          </div>

          <div className="flex gap-3">
            <span className="flex-shrink-0 w-8 h-8 bg-blue-100 text-blue-700 rounded-full flex items-center justify-center font-bold text-sm">3</span>
            <div className="flex-1">
              <p className="font-medium text-gray-700">Запустите Docker</p>
              <div className="bg-gray-900 rounded-lg p-2 mt-1">
                <code className="text-green-400 text-xs font-mono">docker-compose up -d --build</code>
              </div>
            </div>
          </div>

          <div className="flex gap-3">
            <span className="flex-shrink-0 w-8 h-8 bg-green-100 text-green-700 rounded-full flex items-center justify-center font-bold text-sm">✓</span>
            <div className="flex-1">
              <p className="font-medium text-gray-700">Готово!</p>
              <p className="text-sm text-gray-500">
                Web: http://localhost:3000 | Bot: найдите в Telegram
              </p>
            </div>
          </div>
        </div>
      </div>

      {/* Commands */}
      <div className="bg-white rounded-2xl shadow-lg p-6">
        <h3 className="text-xl font-bold text-gray-800 mb-4 flex items-center gap-2">
          🛠️ Полезные команды
        </h3>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
          <div className="bg-gray-50 rounded-xl p-3">
            <p className="text-sm font-medium text-gray-700 mb-1">Запуск</p>
            <code className="text-xs font-mono text-blue-600">docker-compose up -d</code>
          </div>
          <div className="bg-gray-50 rounded-xl p-3">
            <p className="text-sm font-medium text-gray-700 mb-1">Остановка</p>
            <code className="text-xs font-mono text-blue-600">docker-compose down</code>
          </div>
          <div className="bg-gray-50 rounded-xl p-3">
            <p className="text-sm font-medium text-gray-700 mb-1">Логи бота</p>
            <code className="text-xs font-mono text-blue-600">docker-compose logs -f bot</code>
          </div>
          <div className="bg-gray-50 rounded-xl p-3">
            <p className="text-sm font-medium text-gray-700 mb-1">Логи БД</p>
            <code className="text-xs font-mono text-blue-600">docker-compose logs -f postgres</code>
          </div>
          <div className="bg-gray-50 rounded-xl p-3">
            <p className="text-sm font-medium text-gray-700 mb-1">Подключение к БД</p>
            <code className="text-xs font-mono text-blue-600">docker-compose exec postgres psql -U runbuddy</code>
          </div>
          <div className="bg-gray-50 rounded-xl p-3">
            <p className="text-sm font-medium text-gray-700 mb-1">Пересборка</p>
            <code className="text-xs font-mono text-blue-600">docker-compose up -d --build</code>
          </div>
          <div className="bg-gray-50 rounded-xl p-3">
            <p className="text-sm font-medium text-gray-700 mb-1">Статус</p>
            <code className="text-xs font-mono text-blue-600">docker-compose ps</code>
          </div>
          <div className="bg-gray-50 rounded-xl p-3">
            <p className="text-sm font-medium text-gray-700 mb-1">Удаление данных</p>
            <code className="text-xs font-mono text-blue-600">docker-compose down -v</code>
          </div>
        </div>
      </div>
    </div>
  );
}
