import { useState } from 'react';
import { Runner } from '../types';

interface Props {
  onRegister: (runner: Runner) => void;
}

const CITIES = [
  'Москва', 'Санкт-Петербург', 'Новосибирск', 'Екатеринбург', 'Казань',
  'Нижний Новгород', 'Краснодар', 'Самара', 'Ростов-на-Дону', 'Уфа',
  'Красноярск', 'Воронеж', 'Пермь', 'Волгоград', 'Омск', 'Челябинск',
];

const DISTANCES = ['3 км', '5 км', '10 км', '15 км', '21 км', '42 км'];

export default function RegistrationForm({ onRegister }: Props) {
  const [step, setStep] = useState(1);
  const [name, setName] = useState('');
  const [gender, setGender] = useState<'male' | 'female'>('male');
  const [birthDate, setBirthDate] = useState('');
  const [city, setCity] = useState('');
  const [distance, setDistance] = useState('');
  const [pace, setPace] = useState('');
  const [paceMinutes, setPaceMinutes] = useState('');
  const [paceSeconds, setPaceSeconds] = useState('');

  const handlePaceChange = (minutes: string, seconds: string) => {
    setPaceMinutes(minutes);
    setPaceSeconds(seconds);
    if (minutes && seconds) {
      setPace(`${minutes}:${seconds.padStart(2, '0')}`);
    } else {
      setPace('');
    }
  };

  const canProceedStep1 = name.length >= 2;
  const canProceedStep2 = birthDate !== '';
  const canProceedStep3 = city !== '';
  const canProceedStep4 = distance !== '';
  const canProceedStep5 = pace !== '' && paceMinutes !== '' && paceSeconds !== '';

  const handleSubmit = () => {
    const runner: Runner = {
      id: Date.now().toString(),
      name,
      gender,
      birthDate,
      city,
      distance,
      pace,
      avatar: gender === 'male' ? '🏃‍♂️' : '🏃‍♀️',
      registeredAt: new Date().toISOString().split('T')[0],
    };
    onRegister(runner);
  };

  return (
    <div className="max-w-md mx-auto">
      <div className="bg-white rounded-2xl shadow-xl p-6">
        <h2 className="text-2xl font-bold text-gray-800 mb-2">📝 Регистрация</h2>
        <p className="text-gray-500 mb-6">Шаг {step} из 5</p>

        {/* Progress bar */}
        <div className="flex gap-1 mb-8">
          {[1, 2, 3, 4, 5].map((s) => (
            <div
              key={s}
              className={`h-2 flex-1 rounded-full transition-all ${
                s <= step ? 'bg-gradient-to-r from-blue-500 to-purple-500' : 'bg-gray-200'
              }`}
            />
          ))}
        </div>

        {/* Step 1: Name & Gender */}
        {step === 1 && (
          <div className="space-y-4">
            <h3 className="text-lg font-semibold text-gray-700">Как тебя зовут?</h3>
            <input
              type="text"
              value={name}
              onChange={(e) => setName(e.target.value)}
              placeholder="Введи имя"
              className="w-full px-4 py-3 border-2 border-gray-200 rounded-xl focus:border-blue-500 focus:outline-none transition"
            />
            <h3 className="text-lg font-semibold text-gray-700 mt-4">Твой пол</h3>
            <div className="flex gap-3">
              <button
                onClick={() => setGender('male')}
                className={`flex-1 py-3 rounded-xl font-medium transition ${
                  gender === 'male'
                    ? 'bg-blue-100 text-blue-700 border-2 border-blue-500'
                    : 'bg-gray-100 text-gray-600 border-2 border-transparent'
                }`}
              >
                🏃‍♂️ Мужской
              </button>
              <button
                onClick={() => setGender('female')}
                className={`flex-1 py-3 rounded-xl font-medium transition ${
                  gender === 'female'
                    ? 'bg-pink-100 text-pink-700 border-2 border-pink-500'
                    : 'bg-gray-100 text-gray-600 border-2 border-transparent'
                }`}
              >
                🏃‍♀️ Женский
              </button>
            </div>
          </div>
        )}

        {/* Step 2: Birth Date */}
        {step === 2 && (
          <div className="space-y-4">
            <h3 className="text-lg font-semibold text-gray-700">Дата рождения</h3>
            <p className="text-sm text-gray-500">Это нужно для подбора напарника по возрасту</p>
            <input
              type="date"
              value={birthDate}
              onChange={(e) => setBirthDate(e.target.value)}
              className="w-full px-4 py-3 border-2 border-gray-200 rounded-xl focus:border-blue-500 focus:outline-none transition"
            />
          </div>
        )}

        {/* Step 3: City */}
        {step === 3 && (
          <div className="space-y-4">
            <h3 className="text-lg font-semibold text-gray-700">Твой город</h3>
            <select
              value={city}
              onChange={(e) => setCity(e.target.value)}
              className="w-full px-4 py-3 border-2 border-gray-200 rounded-xl focus:border-blue-500 focus:outline-none transition bg-white"
            >
              <option value="">Выбери город</option>
              {CITIES.map((c) => (
                <option key={c} value={c}>{c}</option>
              ))}
            </select>
          </div>
        )}

        {/* Step 4: Distance */}
        {step === 4 && (
          <div className="space-y-4">
            <h3 className="text-lg font-semibold text-gray-700">Любимая дистанция</h3>
            <p className="text-sm text-gray-500">Какую дистанцию ты обычно бегаешь?</p>
            <div className="grid grid-cols-2 gap-3">
              {DISTANCES.map((d) => (
                <button
                  key={d}
                  onClick={() => setDistance(d)}
                  className={`py-3 rounded-xl font-medium transition ${
                    distance === d
                      ? 'bg-blue-100 text-blue-700 border-2 border-blue-500'
                      : 'bg-gray-100 text-gray-600 border-2 border-transparent hover:bg-gray-200'
                  }`}
                >
                  {d}
                </button>
              ))}
            </div>
          </div>
        )}

        {/* Step 5: Pace */}
        {step === 5 && (
          <div className="space-y-4">
            <h3 className="text-lg font-semibold text-gray-700">Твой темп</h3>
            <p className="text-sm text-gray-500">Средний темп на тренировке (мин:сек на 1 км)</p>
            <div className="flex gap-3 items-center">
              <input
                type="number"
                min="3"
                max="12"
                value={paceMinutes}
                onChange={(e) => handlePaceChange(e.target.value, paceSeconds)}
                placeholder="мин"
                className="w-full px-4 py-3 border-2 border-gray-200 rounded-xl focus:border-blue-500 focus:outline-none transition text-center text-lg"
              />
              <span className="text-2xl text-gray-400">:</span>
              <input
                type="number"
                min="0"
                max="59"
                value={paceSeconds}
                onChange={(e) => handlePaceChange(paceMinutes, e.target.value)}
                placeholder="сек"
                className="w-full px-4 py-3 border-2 border-gray-200 rounded-xl focus:border-blue-500 focus:outline-none transition text-center text-lg"
              />
            </div>
            {pace && (
              <p className="text-center text-blue-600 font-medium">
                Темп: {pace} мин/км
              </p>
            )}
          </div>
        )}

        {/* Navigation */}
        <div className="flex gap-3 mt-8">
          {step > 1 && (
            <button
              onClick={() => setStep(step - 1)}
              className="flex-1 py-3 bg-gray-100 text-gray-600 rounded-xl font-medium hover:bg-gray-200 transition"
            >
              ← Назад
            </button>
          )}
          {step < 5 && (
            <button
              onClick={() => setStep(step + 1)}
              disabled={
                (step === 1 && !canProceedStep1) ||
                (step === 2 && !canProceedStep2) ||
                (step === 3 && !canProceedStep3) ||
                (step === 4 && !canProceedStep4)
              }
              className="flex-1 py-3 bg-gradient-to-r from-blue-600 to-purple-600 text-white rounded-xl font-medium hover:shadow-lg transition disabled:opacity-50 disabled:cursor-not-allowed"
            >
              Далее →
            </button>
          )}
          {step === 5 && (
            <button
              onClick={handleSubmit}
              disabled={!canProceedStep5}
              className="flex-1 py-3 bg-gradient-to-r from-green-500 to-emerald-600 text-white rounded-xl font-medium hover:shadow-lg transition disabled:opacity-50 disabled:cursor-not-allowed"
            >
              ✅ Готово!
            </button>
          )}
        </div>
      </div>
    </div>
  );
}
