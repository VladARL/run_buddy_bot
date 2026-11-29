import { Runner } from '../types';
import { calculateAge } from '../data';

interface Props {
  runner: Runner;
  onSelect: () => void;
}

export default function RunnerCard({ runner, onSelect }: Props) {
  const age = calculateAge(runner.birthDate);

  return (
    <div className="bg-white rounded-2xl shadow-md hover:shadow-xl transition-all hover:-translate-y-0.5 p-5">
      <div className="flex items-start gap-4">
        {/* Avatar */}
        <div className="w-14 h-14 rounded-full bg-gradient-to-br from-blue-100 to-purple-100 flex items-center justify-center text-3xl flex-shrink-0">
          {runner.avatar}
        </div>

        {/* Info */}
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 mb-1">
            <h3 className="text-lg font-bold text-gray-800">{runner.name}</h3>
            <span className="text-sm text-gray-400">{age} лет</span>
          </div>
          
          <div className="flex flex-wrap gap-2 mb-3">
            <span className="inline-flex items-center gap-1 px-2.5 py-1 bg-blue-50 text-blue-700 rounded-lg text-xs font-medium">
              📍 {runner.city}
            </span>
            <span className="inline-flex items-center gap-1 px-2.5 py-1 bg-green-50 text-green-700 rounded-lg text-xs font-medium">
              🏁 {runner.distance}
            </span>
            <span className="inline-flex items-center gap-1 px-2.5 py-1 bg-orange-50 text-orange-700 rounded-lg text-xs font-medium">
              ⚡ {runner.pace} мин/км
            </span>
          </div>

          <div className="flex items-center gap-2">
            <button
              onClick={onSelect}
              className="px-4 py-2 bg-gradient-to-r from-blue-600 to-purple-600 text-white rounded-xl text-sm font-medium hover:shadow-lg transition"
            >
              💬 Написать
            </button>
            <span className="text-xs text-gray-400">
              Регистрация: {new Date(runner.registeredAt).toLocaleDateString('ru-RU')}
            </span>
          </div>
        </div>
      </div>
    </div>
  );
}
