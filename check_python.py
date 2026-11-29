#!/usr/bin/env python3
"""
🧪 Проверка синтаксиса Python тестов
"""

import sys
import os
import py_compile

# Добавляем корневую директорию в путь
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def check_syntax():
    """Проверка синтаксиса всех Python файлов"""
    print("🔍 Проверка синтаксиса Python файлов...")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    
    files_to_check = [
        'database.py',
        'runbuddy_bot.py',
        'tests/test_database.py',
        'tests/conftest.py',
    ]
    
    all_ok = True
    
    for file_path in files_to_check:
        if not os.path.exists(file_path):
            print(f"⚠️  Файл не найден: {file_path}")
            continue
        
        try:
            py_compile.compile(file_path, doraise=True)
            print(f"✅ {file_path}")
        except py_compile.PyCompileError as e:
            print(f"❌ {file_path}")
            print(f"   Ошибка: {e}")
            all_ok = False
    
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    
    if all_ok:
        print("✅ Все файлы прошли проверку синтаксиса!")
        return 0
    else:
        print("❌ Обнаружены ошибки синтаксиса")
        return 1


def check_imports():
    """Проверка импортов"""
    print("\n📦 Проверка импортов...")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    
    try:
        from database import calculate_age, pace_to_seconds, format_runner_card
        print("✅ database.py: утилиты импортированы")
    except ImportError as e:
        print(f"❌ database.py: {e}")
        return 1
    
    try:
        from datetime import datetime, date
        # Тестируем функции
        age = calculate_age(datetime(1995, 6, 15))
        print(f"✅ calculate_age(1995-06-15) = {age}")
        
        seconds = pace_to_seconds("5:30")
        print(f"✅ pace_to_seconds('5:30') = {seconds}")
        
        card = format_runner_card({
            'first_name': 'Тест',
            'gender': 'male',
            'city': 'Москва',
            'distance': '10 км',
            'pace': '5:30',
            'age': 30,
        })
        print(f"✅ format_runner_card() работает")
        
    except Exception as e:
        print(f"❌ Ошибка при тестировании функций: {e}")
        return 1
    
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print("✅ Все импорты и функции работают корректно!")
    return 0


if __name__ == "__main__":
    result1 = check_syntax()
    result2 = check_imports()
    
    if result1 == 0 and result2 == 0:
        print("\n🎉 Все проверки пройдены!")
        sys.exit(0)
    else:
        print("\n❌ Обнаружены ошибки")
        sys.exit(1)
