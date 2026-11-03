import { Runner } from './types';

export const DEMO_RUNNERS: Runner[] = [
  {
    id: '1',
    name: 'Алексей',
    gender: 'male',
    birthDate: '1992-05-15',
    city: 'Москва',
    distance: '10 км',
    pace: '5:30',
    avatar: '🏃‍♂️',
    registeredAt: '2024-01-10',
  },
  {
    id: '2',
    name: 'Мария',
    gender: 'female',
    birthDate: '1995-08-22',
    city: 'Санкт-Петербург',
    distance: '5 км',
    pace: '6:00',
    avatar: '🏃‍♀️',
    registeredAt: '2024-01-12',
  },
  {
    id: '3',
    name: 'Дмитрий',
    gender: 'male',
    birthDate: '1988-11-03',
    city: 'Москва',
    distance: '21 км',
    pace: '4:45',
    avatar: '🏃‍♂️',
    registeredAt: '2024-01-15',
  },
  {
    id: '4',
    name: 'Елена',
    gender: 'female',
    birthDate: '1990-03-18',
    city: 'Казань',
    distance: '10 км',
    pace: '5:45',
    avatar: '🏃‍♀️',
    registeredAt: '2024-01-18',
  },
  {
    id: '5',
    name: 'Иван',
    gender: 'male',
    birthDate: '1997-07-29',
    city: 'Новосибирск',
    distance: '5 км',
    pace: '6:30',
    avatar: '🏃‍♂️',
    registeredAt: '2024-01-20',
  },
  {
    id: '6',
    name: 'Ольга',
    gender: 'female',
    birthDate: '1993-12-01',
    city: 'Москва',
    distance: '42 км',
    pace: '5:00',
    avatar: '🏃‍♀️',
    registeredAt: '2024-01-22',
  },
  {
    id: '7',
    name: 'Сергей',
    gender: 'male',
    birthDate: '1985-09-14',
    city: 'Екатеринбург',
    distance: '10 км',
    pace: '5:15',
    avatar: '🏃‍♂️',
    registeredAt: '2024-02-01',
  },
  {
    id: '8',
    name: 'Анна',
    gender: 'female',
    birthDate: '1998-04-07',
    city: 'Санкт-Петербург',
    distance: '5 км',
    pace: '6:15',
    avatar: '🏃‍♀️',
    registeredAt: '2024-02-05',
  },
  {
    id: '9',
    name: 'Максим',
    gender: 'male',
    birthDate: '1991-01-25',
    city: 'Краснодар',
    distance: '21 км',
    pace: '5:00',
    avatar: '🏃‍♂️',
    registeredAt: '2024-02-08',
  },
  {
    id: '10',
    name: 'Наталья',
    gender: 'female',
    birthDate: '1994-06-12',
    city: 'Москва',
    distance: '10 км',
    pace: '5:30',
    avatar: '🏃‍♀️',
    registeredAt: '2024-02-10',
  },
];

export function getRunners(): Runner[] {
  const stored = localStorage.getItem('runbuddy_runners');
  if (stored) {
    return JSON.parse(stored);
  }
  localStorage.setItem('runbuddy_runners', JSON.stringify(DEMO_RUNNERS));
  return DEMO_RUNNERS;
}

export function addRunner(runner: Runner): void {
  const runners = getRunners();
  runners.push(runner);
  localStorage.setItem('runbuddy_runners', JSON.stringify(runners));
}

export function calculateAge(birthDate: string): number {
  const today = new Date();
  const birth = new Date(birthDate);
  let age = today.getFullYear() - birth.getFullYear();
  const monthDiff = today.getMonth() - birth.getMonth();
  if (monthDiff < 0 || (monthDiff === 0 && today.getDate() < birth.getDate())) {
    age--;
  }
  return age;
}

export function paceToSeconds(pace: string): number {
  const parts = pace.split(':');
  return parseInt(parts[0]) * 60 + parseInt(parts[1]);
}
