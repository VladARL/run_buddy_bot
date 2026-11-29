import { useState } from 'react';
import { Runner, SearchFilters } from '../types';
import RunnerCard from './RunnerCard';

interface Props {
  filters: SearchFilters;
  runners: Runner[];
  onSearch: (filters: SearchFilters) => void;
  onSelectPartner: (runner: Runner) => void;
}

const DISTANCES = ['3 км', '5 км', '10 км', '15 км', '21 км', '42 км'];

export default function SearchPanel({ filters, runners, onSearch, onSelectPartner }: Props) {
  const [showFilters, setShowFilters] = useState(false);
  const [localFilters, setLocalFilters] = useState<SearchFilters>(filters);

  const handleSearch = () => {
    onSearch(localFilters);
    setShowFilters(false);
  };

  const resetFilters = () => {
    const reset: SearchFilters = {
      gender: 'any',
      city: '',
      distance: '',
      paceMin: '',
      paceMax: '',
      ageMin: 18,
      ageMax: 80,
    };
    setLocalFilters(reset);
    onSearch(reset);
  };

  return (
    <div className="space-y-4">
      {/* Search Header */}
      <div className="bg-white rounded-2xl shadow-lg p-5">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-xl font-bold text-gray-800">🔍 Поиск напарника</h2>
          <button
            onClick={() => setShowFilters(!showFilters)}
            className={`px-4 py-2 rounded-xl text-sm font-medium transition ${
              showFilters
                ? 'bg-blue-100 text-blue-700'
                : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
            }`}
          >
            ⚙️ Фильтры
          </button>
        </div>

        {/* Filters */}
        {showFilters && (
          <div className="space-y-4 border-t pt-4 animate-in">
            {/* Gender */}
            <div>
              <label className="text-sm font-medium text-gray-600 mb-2 block">Пол</label>
              <div className="flex gap-2">
                {[
                  { value: 'any', label: 'Любой' },
                  { value: 'male', label: '🏃‍♂️ Мужской' },
                  { value: 'female', label: '🏃‍♀️ Женский' },
                ].map((opt) => (
                  <button
                    key={opt.value}
                    onClick={() => setLocalFilters({ ...localFilters, gender: opt.value as SearchFilters['gender'] })}
                    className={`flex-1 py-2 rounded-lg text-sm font-medium transition ${
                      localFilters.gender === opt.value
                        ? 'bg-blue-100 text-blue-700 border border-blue-300'
                        : 'bg-gray-100 text-gray-600 border border-transparent'
                    }`}
                  >
                    {opt.label}
                  </button>
                ))}
              </div>
            </div>

            {/* City */}
            <div>
              <label className="text-sm font-medium text-gray-600 mb-2 block">Город</label>
              <input
                type="text"
                value={localFilters.city}
                onChange={(e) => setLocalFilters({ ...localFilters, city: e.target.value })}
                placeholder="Введи город"
                className="w-full px-4 py-2 border border-gray-200 rounded-lg focus:border-blue-500 focus:outline-none transition"
              />
            </div>

            {/* Distance */}
            <div>
              <label className="text-sm font-medium text-gray-600 mb-2 block">Дистанция</label>
              <div className="flex flex-wrap gap-2">
                <button
                  onClick={() => setLocalFilters({ ...localFilters, distance: '' })}
                  className={`px-3 py-1.5 rounded-lg text-sm transition ${
                    !localFilters.distance
                      ? 'bg-blue-100 text-blue-700 border border-blue-300'
                      : 'bg-gray-100 text-gray-600'
                  }`}
                >
                  Любая
                </button>
                {DISTANCES.map((d) => (
                  <button
                    key={d}
                    onClick={() => setLocalFilters({ ...localFilters, distance: d })}
                    className={`px-3 py-1.5 rounded-lg text-sm transition ${
                      localFilters.distance === d
                        ? 'bg-blue-100 text-blue-700 border border-blue-300'
                        : 'bg-gray-100 text-gray-600'
                    }`}
                  >
                    {d}
                  </button>
                ))}
              </div>
            </div>

            {/* Pace Range */}
            <div>
              <label className="text-sm font-medium text-gray-600 mb-2 block">Диапазон темпа (мин/км)</label>
              <div className="flex gap-2 items-center">
                <input
                  type="text"
                  value={localFilters.paceMin}
                  onChange={(e) => setLocalFilters({ ...localFilters, paceMin: e.target.value })}
                  placeholder="от 4:00"
                  className="flex-1 px-3 py-2 border border-gray-200 rounded-lg focus:border-blue-500 focus:outline-none transition text-sm"
                />
                <span className="text-gray-400">—</span>
                <input
                  type="text"
                  value={localFilters.paceMax}
                  onChange={(e) => setLocalFilters({ ...localFilters, paceMax: e.target.value })}
                  placeholder="до 7:00"
                  className="flex-1 px-3 py-2 border border-gray-200 rounded-lg focus:border-blue-500 focus:outline-none transition text-sm"
                />
              </div>
            </div>

            {/* Age Range */}
            <div>
              <label className="text-sm font-medium text-gray-600 mb-2 block">Возраст</label>
              <div className="flex gap-2 items-center">
                <input
                  type="number"
                  value={localFilters.ageMin}
                  onChange={(e) => setLocalFilters({ ...localFilters, ageMin: parseInt(e.target.value) || 18 })}
                  className="w-20 px-3 py-2 border border-gray-200 rounded-lg focus:border-blue-500 focus:outline-none transition text-sm text-center"
                />
                <span className="text-gray-400">—</span>
                <input
                  type="number"
                  value={localFilters.ageMax}
                  onChange={(e) => setLocalFilters({ ...localFilters, ageMax: parseInt(e.target.value) || 80 })}
                  className="w-20 px-3 py-2 border border-gray-200 rounded-lg focus:border-blue-500 focus:outline-none transition text-sm text-center"
                />
                <span className="text-sm text-gray-500">лет</span>
              </div>
            </div>

            {/* Search/Reset buttons */}
            <div className="flex gap-2 pt-2">
              <button
                onClick={handleSearch}
                className="flex-1 py-2.5 bg-gradient-to-r from-blue-600 to-purple-600 text-white rounded-xl font-medium hover:shadow-lg transition"
              >
                🔍 Искать
              </button>
              <button
                onClick={resetFilters}
                className="px-4 py-2.5 bg-gray-100 text-gray-600 rounded-xl font-medium hover:bg-gray-200 transition"
              >
                ✕
              </button>
            </div>
          </div>
        )}
      </div>

      {/* Results */}
      <div className="space-y-3">
        {runners.length > 0 ? (
          <>
            <p className="text-sm text-gray-500 px-1">
              Найдено напарников: <span className="font-bold text-gray-700">{runners.length}</span>
            </p>
            {runners.map((runner) => (
              <RunnerCard
                key={runner.id}
                runner={runner}
                onSelect={() => onSelectPartner(runner)}
              />
            ))}
          </>
        ) : (
          <div className="text-center py-12 bg-white rounded-2xl shadow">
            <span className="text-5xl mb-3 block">🔍</span>
            <p className="text-gray-500 text-lg">Напарники не найдены</p>
            <p className="text-gray-400 text-sm mt-1">Попробуй изменить фильтры</p>
            <button
              onClick={() => setShowFilters(true)}
              className="mt-4 px-6 py-2 bg-blue-100 text-blue-700 rounded-xl font-medium hover:bg-blue-200 transition"
            >
              Настроить фильтры
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
