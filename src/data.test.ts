import { describe, it, expect } from 'vitest'
import { calculateAge, paceToSeconds } from './data'

describe('calculateAge', () => {
  it('должен корректно вычислять возраст', () => {
    const birthDate = '1995-06-15'
    const age = calculateAge(birthDate)
    expect(age).toBeGreaterThanOrEqual(29)
    expect(age).toBeLessThanOrEqual(30)
  })

  it('должен возвращать правильный возраст для известного года', () => {
    const birthDate = '2000-01-01'
    const age = calculateAge(birthDate)
    expect(age).toBeGreaterThanOrEqual(24)
  })

  it('должен учитывать, был ли день рождения в этом году', () => {
    const today = new Date()
    const currentYear = today.getFullYear()
    
    // Дата рождения в прошлом месяце (день рождения уже был)
    const pastMonth = today.getMonth() === 0 ? 12 : today.getMonth()
    const birthDatePast = `${currentYear - 30}-${String(pastMonth).padStart(2, '0')}-01`
    const agePast = calculateAge(birthDatePast)
    expect(agePast).toBe(30)
  })
})

describe('paceToSeconds', () => {
  it('должен конвертировать темп 5:30 в секунды', () => {
    expect(paceToSeconds('5:30')).toBe(330)
  })

  it('должен конвертировать темп 6:00 в секунды', () => {
    expect(paceToSeconds('6:00')).toBe(360)
  })

  it('должен конвертировать темп 4:45 в секунды', () => {
    expect(paceToSeconds('4:45')).toBe(285)
  })

  it('должен конвертировать темп 7:15 в секунды', () => {
    expect(paceToSeconds('7:15')).toBe(435)
  })

  it('должен обрабатывать темп с одной цифрой минут', () => {
    expect(paceToSeconds('9:30')).toBe(570)
  })
})
