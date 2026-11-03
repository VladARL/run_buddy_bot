import { describe, it, expect, vi } from 'vitest'
import { render, screen, fireEvent } from '@testing-library/react'
import RunnerCard from './RunnerCard'
import type { Runner } from '../types'

describe('RunnerCard', () => {
  const mockRunner: Runner = {
    id: '1',
    name: 'Алексей',
    gender: 'male',
    birthDate: '1995-06-15',
    city: 'Москва',
    distance: '10 км',
    pace: '5:30',
    avatar: '🏃‍♂️',
    registeredAt: '2024-01-10',
  }

  it('должен отображать имя бегуна', () => {
    render(<RunnerCard runner={mockRunner} onSelect={() => {}} />)
    expect(screen.getByText('Алексей')).toBeInTheDocument()
  })

  it('должен отображать город', () => {
    render(<RunnerCard runner={mockRunner} onSelect={() => {}} />)
    expect(screen.getByText('Москва')).toBeInTheDocument()
  })

  it('должен отображать дистанцию', () => {
    render(<RunnerCard runner={mockRunner} onSelect={() => {}} />)
    expect(screen.getByText('10 км')).toBeInTheDocument()
  })

  it('должен отображать темп', () => {
    render(<RunnerCard runner={mockRunner} onSelect={() => {}} />)
    expect(screen.getByText(/5:30/)).toBeInTheDocument()
  })

  it('должен отображать возраст', () => {
    render(<RunnerCard runner={mockRunner} onSelect={() => {}} />)
    const ageText = screen.getByText(/\d+ лет/)
    expect(ageText).toBeInTheDocument()
  })

  it('должен отображать кнопку "Написать"', () => {
    render(<RunnerCard runner={mockRunner} onSelect={() => {}} />)
    expect(screen.getByText('💬 Написать')).toBeInTheDocument()
  })

  it('должен вызывать onSelect при клике на кнопку', () => {
    const mockOnSelect = vi.fn()
    render(<RunnerCard runner={mockRunner} onSelect={mockOnSelect} />)
    const button = screen.getByText('💬 Написать')
    fireEvent.click(button)
    expect(mockOnSelect).toHaveBeenCalledTimes(1)
  })

  it('должен отображать аватар для мужчины', () => {
    render(<RunnerCard runner={mockRunner} onSelect={() => {}} />)
    expect(screen.getByText('🏃‍♂️')).toBeInTheDocument()
  })

  it('должен отображать аватар для женщины', () => {
    const femaleRunner: Runner = {
      ...mockRunner,
      name: 'Мария',
      gender: 'female',
      avatar: '🏃‍♀️',
    }
    render(<RunnerCard runner={femaleRunner} onSelect={() => {}} />)
    expect(screen.getByText('🏃‍♀️')).toBeInTheDocument()
  })
})
