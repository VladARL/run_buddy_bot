export default function DatabaseSchema() {
  return (
    <div className="space-y-6">
      <div className="bg-white rounded-2xl shadow-lg p-6">
        <h3 className="text-xl font-bold text-gray-800 mb-4 flex items-center gap-2">
          🗄️ Схема PostgreSQL
        </h3>
        <p className="text-gray-500 mb-6">
          Все данные бегунов, сообщений и поисков хранятся в PostgreSQL
        </p>

        {/* Tables */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {/* runners table */}
          <div className="border-2 border-blue-200 rounded-xl overflow-hidden">
            <div className="bg-blue-50 px-4 py-2 border-b border-blue-200">
              <span className="font-bold text-blue-800">📋 runners</span>
              <span className="text-xs text-blue-500 ml-2">— профили бегунов</span>
            </div>
            <div className="p-3 space-y-1.5 text-sm font-mono">
              <div className="flex justify-between">
                <span className="text-purple-600">id</span>
                <span className="text-gray-500">SERIAL PK</span>
              </div>
              <div className="flex justify-between">
                <span className="text-purple-600">telegram_id</span>
                <span className="text-gray-500">BIGINT UNIQUE</span>
              </div>
              <div className="flex justify-between">
                <span className="text-purple-600">first_name</span>
                <span className="text-gray-500">VARCHAR(255)</span>
              </div>
              <div className="flex justify-between">
                <span className="text-purple-600">gender</span>
                <span className="text-gray-500">VARCHAR(10)</span>
              </div>
              <div className="flex justify-between">
                <span className="text-purple-600">birth_date</span>
                <span className="text-gray-500">DATE</span>
              </div>
              <div className="flex justify-between">
                <span className="text-purple-600">city</span>
                <span className="text-gray-500">VARCHAR(255)</span>
              </div>
              <div className="flex justify-between">
                <span className="text-purple-600">distance</span>
                <span className="text-gray-500">VARCHAR(50)</span>
              </div>
              <div className="flex justify-between">
                <span className="text-purple-600">pace</span>
                <span className="text-gray-500">VARCHAR(10)</span>
              </div>
              <div className="flex justify-between">
                <span className="text-purple-600">created_at</span>
                <span className="text-gray-500">TIMESTAMP</span>
              </div>
            </div>
          </div>

          {/* messages table */}
          <div className="border-2 border-green-200 rounded-xl overflow-hidden">
            <div className="bg-green-50 px-4 py-2 border-b border-green-200">
              <span className="font-bold text-green-800">💬 messages</span>
              <span className="text-xs text-green-500 ml-2">— сообщения</span>
            </div>
            <div className="p-3 space-y-1.5 text-sm font-mono">
              <div className="flex justify-between">
                <span className="text-purple-600">id</span>
                <span className="text-gray-500">SERIAL PK</span>
              </div>
              <div className="flex justify-between">
                <span className="text-purple-600">sender_id</span>
                <span className="text-gray-500">BIGINT FK→runners</span>
              </div>
              <div className="flex justify-between">
                <span className="text-purple-600">receiver_id</span>
                <span className="text-gray-500">BIGINT FK→runners</span>
              </div>
              <div className="flex justify-between">
                <span className="text-purple-600">text</span>
                <span className="text-gray-500">TEXT</span>
              </div>
              <div className="flex justify-between">
                <span className="text-purple-600">created_at</span>
                <span className="text-gray-500">TIMESTAMP</span>
              </div>
            </div>
          </div>

          {/* search_history table */}
          <div className="border-2 border-orange-200 rounded-xl overflow-hidden">
            <div className="bg-orange-50 px-4 py-2 border-b border-orange-200">
              <span className="font-bold text-orange-800">🔍 search_history</span>
              <span className="text-xs text-orange-500 ml-2">— история поисков</span>
            </div>
            <div className="p-3 space-y-1.5 text-sm font-mono">
              <div className="flex justify-between">
                <span className="text-purple-600">id</span>
                <span className="text-gray-500">SERIAL PK</span>
              </div>
              <div className="flex justify-between">
                <span className="text-purple-600">telegram_id</span>
                <span className="text-gray-500">BIGINT FK→runners</span>
              </div>
              <div className="flex justify-between">
                <span className="text-purple-600">gender_filter</span>
                <span className="text-gray-500">VARCHAR(10)</span>
              </div>
              <div className="flex justify-between">
                <span className="text-purple-600">city_filter</span>
                <span className="text-gray-500">VARCHAR(255)</span>
              </div>
              <div className="flex justify-between">
                <span className="text-purple-600">distance_filter</span>
                <span className="text-gray-500">VARCHAR(50)</span>
              </div>
              <div className="flex justify-between">
                <span className="text-purple-600">pace_min / pace_max</span>
                <span className="text-gray-500">VARCHAR(10)</span>
              </div>
              <div className="flex justify-between">
                <span className="text-purple-600">results_count</span>
                <span className="text-gray-500">INTEGER</span>
              </div>
            </div>
          </div>

          {/* favorites table */}
          <div className="border-2 border-pink-200 rounded-xl overflow-hidden">
            <div className="bg-pink-50 px-4 py-2 border-b border-pink-200">
              <span className="font-bold text-pink-800">❤️ favorites</span>
              <span className="text-xs text-pink-500 ml-2">— избранные напарники</span>
            </div>
            <div className="p-3 space-y-1.5 text-sm font-mono">
              <div className="flex justify-between">
                <span className="text-purple-600">id</span>
                <span className="text-gray-500">SERIAL PK</span>
              </div>
              <div className="flex justify-between">
                <span className="text-purple-600">telegram_id</span>
                <span className="text-gray-500">BIGINT FK→runners</span>
              </div>
              <div className="flex justify-between">
                <span className="text-purple-600">favorite_id</span>
                <span className="text-gray-500">BIGINT FK→runners</span>
              </div>
              <div className="flex justify-between">
                <span className="text-purple-600">created_at</span>
                <span className="text-gray-500">TIMESTAMP</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* SQL Examples */}
      <div className="bg-white rounded-2xl shadow-lg p-6">
        <h3 className="text-xl font-bold text-gray-800 mb-4 flex items-center gap-2">
          💡 Примеры SQL-запросов
        </h3>
        <div className="space-y-3">
          <div className="bg-gray-900 rounded-xl p-4 overflow-x-auto">
            <pre className="text-green-400 text-sm font-mono whitespace-pre-wrap">
{`-- Поиск напарников из Москвы с темпом 5:00-6:00
SELECT *, EXTRACT(YEAR FROM age(birth_date))::int AS age
FROM runners
WHERE city ILIKE '%москва%'
  AND distance = '10 км'
  AND pace_to_seconds(pace) BETWEEN 300 AND 360;`}
            </pre>
          </div>
          <div className="bg-gray-900 rounded-xl p-4 overflow-x-auto">
            <pre className="text-green-400 text-sm font-mono whitespace-pre-wrap">
{`-- Статистика по городам
SELECT city, COUNT(*) as runners_count
FROM runners
GROUP BY city
ORDER BY runners_count DESC;`}
            </pre>
          </div>
          <div className="bg-gray-900 rounded-xl p-4 overflow-x-auto">
            <pre className="text-green-400 text-sm font-mono whitespace-pre-wrap">
{`-- Топ-5 самых популярных напарников
SELECT r.first_name, COUNT(f.id) as favorites_count
FROM runners r
JOIN favorites f ON r.telegram_id = f.favorite_id
GROUP BY r.telegram_id, r.first_name
ORDER BY favorites_count DESC LIMIT 5;`}
            </pre>
          </div>
        </div>
      </div>

      {/* Tech Stack */}
      <div className="bg-white rounded-2xl shadow-lg p-6">
        <h3 className="text-xl font-bold text-gray-800 mb-4 flex items-center gap-2">
          ⚙️ Технологический стек
        </h3>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
          <div className="bg-blue-50 rounded-xl p-3 text-center">
            <span className="text-2xl block mb-1">🐍</span>
            <p className="text-sm font-medium text-blue-800">Python 3.10+</p>
          </div>
          <div className="bg-green-50 rounded-xl p-3 text-center">
            <span className="text-2xl block mb-1">🐘</span>
            <p className="text-sm font-medium text-green-800">PostgreSQL</p>
          </div>
          <div className="bg-purple-50 rounded-xl p-3 text-center">
            <span className="text-2xl block mb-1">⚡</span>
            <p className="text-sm font-medium text-purple-800">asyncpg</p>
          </div>
          <div className="bg-orange-50 rounded-xl p-3 text-center">
            <span className="text-2xl block mb-1">🤖</span>
            <p className="text-sm font-medium text-orange-800">python-telegram-bot</p>
          </div>
        </div>
      </div>
    </div>
  );
}
