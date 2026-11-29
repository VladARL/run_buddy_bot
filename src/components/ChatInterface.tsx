import { useState } from 'react';
import { Runner } from '../types';
import { calculateAge } from '../data';

interface Props {
  partner: Runner;
  onBack: () => void;
}

interface Message {
  id: string;
  text: string;
  fromMe: boolean;
  time: string;
}

export default function ChatInterface({ partner, onBack }: Props) {
  const [messages, setMessages] = useState<Message[]>([
    {
      id: '1',
      text: `Привет! Я ${partner.name}. Рад(а) знакомству! 🏃`,
      fromMe: false,
      time: '12:00',
    },
  ]);
  const [input, setInput] = useState('');

  const age = calculateAge(partner.birthDate);

  const sendMessage = () => {
    if (!input.trim()) return;

    const now = new Date();
    const timeStr = `${now.getHours().toString().padStart(2, '0')}:${now.getMinutes().toString().padStart(2, '0')}`;

    const newMessage: Message = {
      id: Date.now().toString(),
      text: input.trim(),
      fromMe: true,
      time: timeStr,
    };

    setMessages([...messages, newMessage]);
    setInput('');

    // Simulate reply
    setTimeout(() => {
      const replies = [
        'Отлично! Давай побежим вместе! 🏃‍♂️',
        'Звучит здорово! Во сколько встретимся?',
        'Я как раз искал(а) напарника! 😊',
        'Да, давай! Где обычно бегаешь?',
        'Класс! Мой любимый маршрут — в парке. Присоединяйся!',
        'Супер! Давай попробуем на этой неделе?',
      ];
      const reply: Message = {
        id: (Date.now() + 1).toString(),
        text: replies[Math.floor(Math.random() * replies.length)],
        fromMe: false,
        time: timeStr,
      };
      setMessages((prev) => [...prev, reply]);
    }, 1500);
  };

  return (
    <div className="max-w-md mx-auto">
      {/* Chat Header */}
      <div className="bg-white rounded-2xl shadow-lg p-4 mb-4">
        <div className="flex items-center gap-3">
          <button
            onClick={onBack}
            className="w-8 h-8 rounded-full bg-gray-100 flex items-center justify-center text-gray-600 hover:bg-gray-200 transition"
          >
            ←
          </button>
          <div className="w-10 h-10 rounded-full bg-gradient-to-br from-blue-100 to-purple-100 flex items-center justify-center text-xl">
            {partner.avatar}
          </div>
          <div className="flex-1">
            <h3 className="font-bold text-gray-800">{partner.name}</h3>
            <p className="text-xs text-gray-500">{partner.city} • {age} лет • {partner.distance}</p>
          </div>
          <div className="text-right">
            <span className="inline-block w-2 h-2 bg-green-400 rounded-full"></span>
            <p className="text-xs text-gray-500">онлайн</p>
          </div>
        </div>
      </div>

      {/* Partner Info Card */}
      <div className="bg-gradient-to-r from-blue-50 to-purple-50 rounded-2xl p-4 mb-4 border border-blue-100">
        <div className="flex flex-wrap gap-2">
          <span className="px-2.5 py-1 bg-white text-blue-700 rounded-lg text-xs font-medium shadow-sm">
            📍 {partner.city}
          </span>
          <span className="px-2.5 py-1 bg-white text-green-700 rounded-lg text-xs font-medium shadow-sm">
            🏁 {partner.distance}
          </span>
          <span className="px-2.5 py-1 bg-white text-orange-700 rounded-lg text-xs font-medium shadow-sm">
            ⚡ {partner.pace} мин/км
          </span>
          <span className="px-2.5 py-1 bg-white text-purple-700 rounded-lg text-xs font-medium shadow-sm">
            🎂 {age} лет
          </span>
        </div>
      </div>

      {/* Messages */}
      <div className="bg-white rounded-2xl shadow-lg p-4 mb-4 min-h-[300px] max-h-[400px] overflow-y-auto">
        <div className="space-y-3">
          {messages.map((msg) => (
            <div
              key={msg.id}
              className={`flex ${msg.fromMe ? 'justify-end' : 'justify-start'}`}
            >
              <div
                className={`max-w-[75%] px-4 py-2.5 rounded-2xl ${
                  msg.fromMe
                    ? 'bg-gradient-to-r from-blue-600 to-purple-600 text-white rounded-br-md'
                    : 'bg-gray-100 text-gray-800 rounded-bl-md'
                }`}
              >
                <p className="text-sm">{msg.text}</p>
                <p className={`text-xs mt-1 ${msg.fromMe ? 'text-blue-200' : 'text-gray-400'}`}>
                  {msg.time}
                </p>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Input */}
      <div className="bg-white rounded-2xl shadow-lg p-3 flex gap-2">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => e.key === 'Enter' && sendMessage()}
          placeholder="Напиши сообщение..."
          className="flex-1 px-4 py-2.5 bg-gray-100 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 transition text-sm"
        />
        <button
          onClick={sendMessage}
          disabled={!input.trim()}
          className="w-10 h-10 bg-gradient-to-r from-blue-600 to-purple-600 text-white rounded-xl flex items-center justify-center hover:shadow-lg transition disabled:opacity-50"
        >
          ➤
        </button>
      </div>
    </div>
  );
}
