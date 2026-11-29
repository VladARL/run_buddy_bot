import { useState, useEffect } from 'react';
import { Runner, SearchFilters } from './types';
import { getRunners, addRunner, calculateAge, paceToSeconds } from './data';
import RegistrationForm from './components/RegistrationForm';
import SearchPanel from './components/SearchPanel';
import RunnerCard from './components/RunnerCard';
import ChatInterface from './components/ChatInterface';
import DatabaseSchema from './components/DatabaseSchema';
import DockerGuide from './components/DockerGuide';

type View = 'home' | 'register' | 'search' | 'chat';

function App() {
  const [view, setView] = useState<View>('home');
  const [runners, setRunners] = useState<Runner[]>([]);
  const [filteredRunners, setFilteredRunners] = useState<Runner[]>([]);
  const [currentUser, setCurrentUser] = useState<Runner | null>(null);
  const [selectedPartner, setSelectedPartner] = useState<Runner | null>(null);
  const [filters, setFilters] = useState<SearchFilters>({
    gender: 'any',
    city: '',
    distance: '',
    paceMin: '',
    paceMax: '',
    ageMin: 18,
    ageMax: 80,
  });

  useEffect(() => {
    const stored = localStorage.getItem('runbuddy_current_user');
    if (stored) {
      setCurrentUser(JSON.parse(stored));
    }
    setRunners(getRunners());
  }, []);

  const handleRegister = (runner: Runner) => {
    addRunner(runner);
    setCurrentUser(runner);
    localStorage.setItem('runbuddy_current_user', JSON.stringify(runner));
    setRunners(getRunners());
    setView('search');
  };

  const filterRunners = (searchFilters: SearchFilters): Runner[] => {
    return runners.filter((r) => {
      if (currentUser && r.id === currentUser.id) return false;

      if (searchFilters.gender !== 'any' && r.gender !== searchFilters.gender) return false;

      if (searchFilters.city && !r.city.toLowerCase().includes(searchFilters.city.toLowerCase())) {
        return false;
      }

      if (searchFilters.distance && r.distance !== searchFilters.distance) {
        return false;
      }

      const age = calculateAge(r.birthDate);
      if (age < searchFilters.ageMin || age > searchFilters.ageMax) return false;

      if (searchFilters.paceMin) {
        const runnerPace = paceToSeconds(r.pace);
        const minPace = paceToSeconds(searchFilters.paceMin);
        if (runnerPace < minPace) return false;
      }

      if (searchFilters.paceMax) {
        const runnerPace = paceToSeconds(r.pace);
        const maxPace = paceToSeconds(searchFilters.paceMax);
        if (runnerPace > maxPace) return false;
      }

      return true;
    });
  };

  const handleSearch = (searchFilters: SearchFilters) => {
    setFilters(searchFilters);
    const results = filterRunners(searchFilters);
    setFilteredRunners(results);
    setView('search');
  };

  // Auto-show all runners when navigating to search
  useEffect(() => {
    if (view === 'search' && filteredRunners.length === 0 && runners.length > 0) {
      const defaultFilters: SearchFilters = {
        gender: 'any',
        city: '',
        distance: '',
        paceMin: '',
        paceMax: '',
        ageMin: 18,
        ageMax: 80,
      };
      setFilters(defaultFilters);
      setFilteredRunners(filterRunners(defaultFilters));
    }
  }, [view, runners]);

  const handleSelectPartner = (partner: Runner) => {
    setSelectedPartner(partner);
    setView('chat');
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-indigo-50 to-purple-50">
      {/* Header */}
      <header className="bg-white/80 backdrop-blur-md shadow-sm sticky top-0 z-50">
        <div className="max-w-4xl mx-auto px-4 py-3 flex items-center justify-between">
          <button onClick={() => setView('home')} className="flex items-center gap-2 hover:opacity-80 transition">
            <span className="text-2xl">🏃‍♂️</span>
            <h1 className="text-xl font-bold bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent">
              RunBuddy
            </h1>
          </button>
          <nav className="flex gap-2">
            {currentUser && (
              <>
                <button
                  onClick={() => setView('search')}
                  className={`px-3 py-1.5 rounded-lg text-sm font-medium transition ${
                    view === 'search' ? 'bg-blue-100 text-blue-700' : 'text-gray-600 hover:bg-gray-100'
                  }`}
                >
                  🔍 Поиск
                </button>
                <button
                  onClick={() => setView('chat')}
                  className={`px-3 py-1.5 rounded-lg text-sm font-medium transition ${
                    view === 'chat' ? 'bg-blue-100 text-blue-700' : 'text-gray-600 hover:bg-gray-100'
                  }`}
                >
                  💬 Чат
                </button>
              </>
            )}
          </nav>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-4xl mx-auto px-4 py-6">
        {view === 'home' && (
          <HomePage
            currentUser={currentUser}
            onRegister={() => setView('register')}
            onSearch={() => setView('search')}
          />
        )}
        {view === 'register' && (
          <RegistrationForm onRegister={handleRegister} />
        )}
        {view === 'search' && (
          <SearchPanel
            filters={filters}
            runners={filteredRunners}
            onSearch={handleSearch}
            onSelectPartner={handleSelectPartner}
          />
        )}
        {view === 'chat' && selectedPartner && (
          <ChatInterface partner={selectedPartner} onBack={() => setView('search')} />
        )}
        {view === 'chat' && !selectedPartner && (
          <div className="text-center py-20">
            <span className="text-6xl mb-4 block">💬</span>
            <p className="text-gray-500 text-lg">Выберите напарника из поиска</p>
            <button
              onClick={() => setView('search')}
              className="mt-4 px-6 py-2 bg-blue-600 text-white rounded-xl hover:bg-blue-700 transition"
            >
              Перейти к поиску
            </button>
          </div>
        )}
      </main>
    </div>
  );
}

function HomePage({
  currentUser,
  onRegister,
  onSearch,
}: {
  currentUser: Runner | null;
  onRegister: () => void;
  onSearch: () => void;
}) {
  return (
    <div className="text-center py-12">
      <div className="mb-8">
        <span className="text-7xl mb-4 block animate-bounce">🏃‍♂️</span>
        <h2 className="text-4xl font-bold text-gray-800 mb-3">Найди напарника для бега</h2>
        <p className="text-lg text-gray-500 max-w-md mx-auto">
          Зарегистрируйся, укажи свои параметры и найди идеального напарника для совместных пробежек
        </p>
      </div>

      {currentUser ? (
        <div className="space-y-4">
          <div className="bg-white rounded-2xl p-6 shadow-lg max-w-sm mx-auto">
            <div className="text-4xl mb-2">{currentUser.avatar}</div>
            <h3 className="text-xl font-bold text-gray-800">{currentUser.name}</h3>
            <p className="text-gray-500">{currentUser.city} • {currentUser.distance}</p>
            <p className="text-gray-500">Темп: {currentUser.pace} мин/км</p>
          </div>
          <button
            onClick={onSearch}
            className="px-8 py-3 bg-gradient-to-r from-blue-600 to-purple-600 text-white rounded-xl text-lg font-semibold hover:shadow-lg hover:scale-105 transition-all"
          >
            🔍 Найти напарника
          </button>
        </div>
      ) : (
        <button
          onClick={onRegister}
          className="px-8 py-3 bg-gradient-to-r from-blue-600 to-purple-600 text-white rounded-xl text-lg font-semibold hover:shadow-lg hover:scale-105 transition-all"
        >
          🚀 Начать
        </button>
      )}

      <div className="mt-12 grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="bg-white/60 backdrop-blur rounded-2xl p-6 shadow">
          <span className="text-3xl mb-2 block">📝</span>
          <h3 className="font-bold text-gray-700 mb-1">Регистрация</h3>
          <p className="text-sm text-gray-500">Укажи пол, возраст, город, дистанцию и темп</p>
        </div>
        <div className="bg-white/60 backdrop-blur rounded-2xl p-6 shadow">
          <span className="text-3xl mb-2 block">🔍</span>
          <h3 className="font-bold text-gray-700 mb-1">Поиск</h3>
          <p className="text-sm text-gray-500">Найди подходящего напарника по параметрам</p>
        </div>
        <div className="bg-white/60 backdrop-blur rounded-2xl p-6 shadow">
          <span className="text-3xl mb-2 block">🤝</span>
          <h3 className="font-bold text-gray-700 mb-1">Напарник</h3>
          <p className="text-sm text-gray-500">Свяжись и договорись о совместной пробежке</p>
        </div>
      </div>

      {/* PostgreSQL Section */}
      <div className="mt-12">
        <DatabaseSchema />
      </div>

      {/* Docker Section */}
      <div className="mt-12">
        <DockerGuide />
      </div>
    </div>
  );
}

export default App;
