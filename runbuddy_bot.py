"""
🏃‍♂️ RunBuddy — Telegram бот для поиска напарника для бега
   Версия с PostgreSQL

Установка:
    pip install python-telegram-bot asyncpg python-dotenv

Настройка PostgreSQL:
    1. Установите PostgreSQL
    2. Создайте базу данных: CREATE DATABASE runbuddy;
    3. Установите переменную окружения DATABASE_URL или отредактируйте database.py

Запуск:
    export BOT_TOKEN="ваш_токен"
    export DATABASE_URL="postgresql://user:pass@localhost:5432/runbuddy"
    python runbuddy_bot.py
"""


import os
import asyncio
from datetime import datetime
from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    ReplyKeyboardMarkup,
    ReplyKeyboardRemove,
)
from telegram.error import BadRequest
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ConversationHandler,
    filters,
    ContextTypes,
)

import database as db

from dotenv import load_dotenv

load_dotenv()  # читает .env из текущей папки

BOT_TOKEN = os.getenv("BOT_TOKEN")
if not BOT_TOKEN:
    raise SystemExit("BOT_TOKEN не задан — проверь .env")

# Состояния диалога
(
    GENDER,
    BIRTH_DATE,
    CITY,
    DISTANCE,
    PACE,
    SEARCH_GENDER,
    SEARCH_CITY,
    SEARCH_DISTANCE,
    SEARCH_PACE_MIN,
    SEARCH_PACE_MAX,
) = range(10)


# ==================== УТИЛИТЫ ====================

def calculate_age(birth_date) -> int:
    """Вычисление возраста"""
    if isinstance(birth_date, datetime):
        birth = birth_date
    else:
        birth = datetime.combine(birth_date, datetime.min.time())
    today = datetime.today()
    age = today.year - birth.year
    if (today.month, today.day) < (birth.month, birth.day):
        age -= 1
    return age


def format_runner_card(runner: dict, index: int = None) -> str:
    """Форматирование карточки бегуна"""
    age = runner.get("age") or calculate_age(runner["birth_date"])
    gender_emoji = "🏃‍♂️" if runner["gender"] == "male" else "🏃‍♀️"
    prefix = f"{index}. " if index else ""

    return (
        f"{prefix}{gender_emoji} *{runner['first_name']}* ({age} лет)\n"
        f"   📍 {runner['city']} | 🏁 {runner['distance']} | ⚡ {runner['pace']} мин/км"
    )


async def safe_edit_message(query, text, reply_markup=None, parse_mode=None):
    """Редактирование сообщения с игнорированием ошибки 'message is not modified'."""
    try:
        await query.edit_message_text(
            text, reply_markup=reply_markup, parse_mode=parse_mode
        )
    except BadRequest as e:
        if "not modified" not in str(e).lower():
            raise


# ==================== КОМАНДЫ ====================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /start"""
    keyboard = [
        [InlineKeyboardButton("📝 Зарегистрироваться", callback_data="register")],
        [InlineKeyboardButton("🔍 Найти напарника", callback_data="search")],
        [InlineKeyboardButton("❤️ Избранное", callback_data="favorites")],
        [InlineKeyboardButton("👤 Мой профиль", callback_data="profile")],
        [InlineKeyboardButton("ℹ️ Помощь", callback_data="help")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    count = await db.get_runners_count()

    await update.message.reply_text(
        f"🏃‍♂️ *Привет! Я RunBuddy — бот для поиска напарника для бега!*\n\n"
        f"👥 В базе уже *{count}* бегунов!\n\n"
        "Я помогу Вам найти идеального напарника для совместных пробежек.\n\n"
        "Что умею:\n"
        "• 📝 Регистрация с указанием параметров\n"
        "• 🔍 Поиск напарника по фильтрам\n"
        "• ❤️ Избранные напарники\n"
        "• 🗄️ Данные хранятся в PostgreSQL\n\n"
        "Выберите действие:",
        reply_markup=reply_markup,
        parse_mode="Markdown",
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /help"""
    await update.message.reply_text(
        "📋 *Как пользоваться ботом:*\n\n"
        "1️⃣ Нажмите /register или кнопку «Зарегистрироваться»\n"
        "2️⃣ Укажите свои параметры:\n"
        "   • Пол\n"
        "   • Дата рождения\n"
        "   • Город\n"
        "   • Любимая дистанция\n"
        "   • Средний темп\n\n"
        "3️⃣ Нажмите /search или «Найти напарника»\n"
        "4️⃣ Настрой фильтры поиска\n"
        "5️⃣ Выберите подходящего напарника!\n\n"
        "Команды:\n"
        "/start — Главное меню\n"
        "/register — Регистрация\n"
        "/search — Поиск напарника\n"
        "/profile — Мой профиль\n"
        "/favorites — Избранные напарники\n"
        "/history — История поисков\n"
        "/delete — Удалить мои данные\n"
        "/help — Помощь\n\n"
        "🗄️ Все данные хранятся в PostgreSQL",
        parse_mode="Markdown",
    )


# ==================== РЕГИСТРАЦИЯ ====================

async def register_start(
        update: Update,
        context: ContextTypes.DEFAULT_TYPE,
        *,
        force: bool = False,
):
    """Начало регистрации.

    force=False (по умолчанию) — если пользователь уже зарегистрирован,
        показываем предупреждение и предлагаем «Обновить данные».
    force=True — принудительно начинаем регистрацию заново (для кнопки
        «Обновить данные» / reregister).
    """
    # Всегда гасим "часики" на inline-кнопке
    if update.callback_query:
        await update.callback_query.answer()

    user_id = update.effective_user.id

    # --- Проверка "уже зарегистрирован" ---
    if not force:
        existing = await db.get_runner(user_id)
        if existing:
            keyboard = [
                [InlineKeyboardButton("✏️ Обновить данные", callback_data="reregister")],
                [InlineKeyboardButton("❌ Отмена", callback_data="start")],
            ]
            text = (
                "⚠️ Вы уже зарегистрированы!\n\n"
                f"📍 {existing['city']} | 🏁 {existing['distance']} | "
                f"⚡ {existing['pace']} мин/км\n\n"
                "Хотите обновить данные?"
            )
            if update.callback_query:
                await safe_edit_message(
                    update.callback_query,
                    text,
                    reply_markup=InlineKeyboardMarkup(keyboard),
                )
            else:
                await update.message.reply_text(
                    text, reply_markup=InlineKeyboardMarkup(keyboard)
                )
            return ConversationHandler.END

    # --- Принудительная регистрация: чистим остатки предыдущей сессии ---
    for key in ("gender", "birth_date", "city", "distance", "pace"):
        context.user_data.pop(key, None)

    keyboard = [
        [InlineKeyboardButton("🏃‍♂️ Мужской", callback_data="male")],
        [InlineKeyboardButton("🏃‍♀️ Женский", callback_data="female")],
    ]
    text = "📝 *Регистрация*\n\nШаг 1/5: Укажите свой пол:"

    if update.callback_query:
        await safe_edit_message(
            update.callback_query,
            text,
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="Markdown",
        )
    else:
        await update.message.reply_text(
            text,
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="Markdown",
        )
    return GENDER


async def reregister_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Принудительный вход в регистрацию (кнопка «Обновить данные»)."""
    return await register_start(update, context, force=True)


async def register_gender(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Сохранение пола"""
    query = update.callback_query
    await query.answer()

    gender = query.data
    context.user_data["gender"] = gender

    gender_text = "мужской" if gender == "male" else "женский"
    await query.edit_message_text(
        f"📝 *Регистрация*\n\nПол: {gender_text} ✅\n\n"
        "Шаг 2/5: Укажите дату рождения в формате ГГГГ-ММ-ДД\n"
        "_(например: 1995-06-15)_",
        parse_mode="Markdown",
    )
    return BIRTH_DATE


async def register_birth_date(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Сохранение даты рождения"""
    text = update.message.text.strip()

    try:
        date = datetime.strptime(text, "%Y-%m-%d")
        if date > datetime.today():
            raise ValueError("Дата в будущем")
        age = calculate_age(date)
        if age < 10 or age > 100:
            raise ValueError("Некорректный возраст")
    except ValueError:
        await update.message.reply_text(
            "❌ Неверный формат даты. Укажите в формате ГГГГ-ММ-ДД\n"
            "_(например: 1995-06-15)_",
            parse_mode="Markdown",
        )
        return BIRTH_DATE

    context.user_data["birth_date"] = text
    age = calculate_age(date)

    await update.message.reply_text(
        f"📝 *Регистрация*\n\nДата рождения: {text} ({age} лет) ✅\n\n"
        "Шаг 3/5: Укажите свой город:",
        parse_mode="Markdown",
    )
    return CITY


async def register_city(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Сохранение города"""
    city = update.message.text.strip()

    if len(city) < 2:
        await update.message.reply_text("❌ Название города слишком короткое. Попробуй ещё раз:")
        return CITY

    context.user_data["city"] = city

    keyboard = [
        ["3 км", "5 км"],
        ["10 км", "15 км"],
        ["21 км (полумарафон)", "42 км (марафон)"],
    ]
    reply_markup = ReplyKeyboardMarkup(keyboard, one_time_keyboard=True, resize_keyboard=True)

    await update.message.reply_text(
        f"📝 *Регистрация*\n\nГород: {city} ✅\n\n"
        "Шаг 4/5: Выберите любимую дистанцию:",
        reply_markup=reply_markup,
        parse_mode="Markdown",
    )
    return DISTANCE


async def register_distance(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Сохранение дистанции"""
    distance = update.message.text.strip()

    distance_mapping = {
        "3": "3 км", "3км": "3 км", "3 км": "3 км",
        "5": "5 км", "5км": "5 км", "5 км": "5 км",
        "10": "10 км", "10км": "10 км", "10 км": "10 км",
        "15": "15 км", "15км": "15 км", "15 км": "15 км",
        "21": "21 км (полумарафон)", "21км": "21 км (полумарафон)",
        "21 км": "21 км (полумарафон)", "полумарафон": "21 км (полумарафон)",
        "21 км (полумарафон)": "21 км (полумарафон)",
        "42": "42 км (марафон)", "42км": "42 км (марафон)",
        "42 км": "42 км (марафон)", "марафон": "42 км (марафон)",
        "42 км (марафон)": "42 км (марафон)",
    }

    normalized_distance = distance_mapping.get(distance.lower())

    if not normalized_distance:
        await update.message.reply_text(
            "❌ Выберите дистанцию из списка:\n\n"
            "Нажмите на кнопку или введите число:\n"
            "• 3 (3 км)\n"
            "• 5 (5 км)\n"
            "• 10 (10 км)\n"
            "• 15 (15 км)\n"
            "• 21 (полумарафон)\n"
            "• 42 (марафон)",
            reply_markup=ReplyKeyboardMarkup(
                [["3 км", "5 км"], ["10 км", "15 км"], ["21 км (полумарафон)", "42 км (марафон)"]],
                one_time_keyboard=True,
                resize_keyboard=True,
            ),
        )
        return DISTANCE

    context.user_data["distance"] = normalized_distance

    await update.message.reply_text(
        f"📝 *Регистрация*\n\nДистанция: {normalized_distance} ✅\n\n"
        "Шаг 5/5: Укажите свой средний темп в формате ММ:СС (минут на километр)\n"
        "_(например: 5:30 — это 5 минут 30 секунд на километр)_",
        reply_markup=ReplyKeyboardRemove(),
        parse_mode="Markdown",
    )
    return PACE


async def register_pace(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Сохранение темпа и завершение регистрации"""
    text = update.message.text.strip()

    try:
        parts = text.split(":")
        if len(parts) != 2:
            raise ValueError()
        minutes = int(parts[0])
        seconds = int(parts[1])
        if not (3 <= minutes <= 12 and 0 <= seconds <= 59):
            raise ValueError()
        pace = f"{minutes}:{seconds:02d}"
    except (ValueError, IndexError):
        await update.message.reply_text(
            "❌ Неверный формат темпа. Укажите в формате ММ:СС\n"
            "_(например: 5:30)_",
            parse_mode="Markdown",
        )
        return PACE

    context.user_data["pace"] = pace

    user_id = update.effective_user.id
    runner_data = await db.save_runner(
        telegram_id=user_id,
        username=update.effective_user.username or "",
        first_name=update.effective_user.first_name,
        gender=context.user_data["gender"],
        birth_date=context.user_data["birth_date"],
        city=context.user_data["city"],
        distance=context.user_data["distance"],
        pace=pace,
    )

    age = calculate_age(datetime.strptime(context.user_data["birth_date"], "%Y-%m-%d"))
    gender_emoji = "🏃‍♂️" if context.user_data["gender"] == "male" else "🏃‍♀️"

    await update.message.reply_text(
        f"✅ *Регистрация завершена!*\n\n"
        f"💾 Данные сохранены в PostgreSQL\n\n"
        f"{gender_emoji} *Ваш профиль:*\n"
        f"• Имя: {runner_data['first_name']}\n"
        f"• Возраст: {age} лет\n"
        f"• Город: {context.user_data['city']}\n"
        f"• Дистанция: {context.user_data['distance']}\n"
        f"• Темп: {pace} мин/км\n\n"
        f"Теперь Вы можете найти напарника! Нажмите /search 👇",
        reply_markup=InlineKeyboardMarkup(
            [[InlineKeyboardButton("🔍 Найти напарника", callback_data="search")]]
        ),
        parse_mode="Markdown",
    )
    return ConversationHandler.END


# ==================== ПОИСК ====================

async def search_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Начало поиска"""
    user_data = await db.get_runner(update.effective_user.id)

    if not user_data:
        register_kb = InlineKeyboardMarkup(
            [[InlineKeyboardButton("📝 Зарегистрироваться", callback_data="register")]]
        )
        if update.callback_query:
            await update.callback_query.answer()
            await update.callback_query.edit_message_text(
                "❌ Сначала зарегистрируйтесь! Нажмите /register",
                reply_markup=register_kb,
            )
        else:
            await update.message.reply_text(
                "❌ Сначала зарегистрируйтесь! Нажмите /register",
                reply_markup=register_kb,
            )
        return ConversationHandler.END

    search_kb = InlineKeyboardMarkup([
        [InlineKeyboardButton("🏃‍♂️ Мужчину", callback_data="search_male")],
        [InlineKeyboardButton("🏃‍♀️ Женщину", callback_data="search_female")],
        [InlineKeyboardButton("👥 Не важно", callback_data="search_any")],
    ])
    text = "🔍 *Поиск напарника*\n\nШаг 1/4: Кого ищешь?"

    if update.callback_query:
        await update.callback_query.answer()
        await update.callback_query.edit_message_text(
            text, reply_markup=search_kb, parse_mode="Markdown"
        )
    else:
        await update.message.reply_text(
            text, reply_markup=search_kb, parse_mode="Markdown"
        )
    return SEARCH_GENDER


async def search_gender(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Фильтр по полу"""
    query = update.callback_query
    await query.answer()

    gender = query.data.replace("search_", "")
    context.user_data["search_gender"] = gender

    await query.edit_message_text(
        "🔍 *Поиск напарника*\n\nШаг 2/4: Укажите город (или «Любой»):",
        parse_mode="Markdown",
    )
    return SEARCH_CITY


async def search_city(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Фильтр по городу"""
    city = update.message.text.strip()
    context.user_data["search_city"] = city if city.lower() != "любой" else ""

    keyboard = [
        ["3 км", "5 км"],
        ["10 км", "15 км"],
        ["21 км (полумарафон)", "42 км (марафон)"],
        ["Любая"],
    ]
    reply_markup = ReplyKeyboardMarkup(keyboard, one_time_keyboard=True, resize_keyboard=True)

    await update.message.reply_text(
        "🔍 *Поиск напарника*\n\nШаг 3/4: Выберите дистанцию:",
        reply_markup=reply_markup,
        parse_mode="Markdown",
    )
    return SEARCH_DISTANCE


async def search_distance(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Фильтр по дистанции"""
    distance = update.message.text.strip()
    context.user_data["search_distance"] = distance if distance != "Любая" else ""

    await update.message.reply_text(
        "🔍 *Поиск напарника*\n\nШаг 4/4: Укажите минимальный темп (ММ:СС) или «Любой»:",
        reply_markup=ReplyKeyboardRemove(),
        parse_mode="Markdown",
    )
    return SEARCH_PACE_MIN


async def search_pace_min(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Минимальный темп"""
    text = update.message.text.strip()

    if text.lower() == "любой":
        context.user_data["search_pace_min"] = ""
        context.user_data["search_pace_max"] = ""
        return await perform_search(update, context)

    try:
        parts = text.split(":")
        if len(parts) != 2:
            raise ValueError()
        minutes = int(parts[0])
        seconds = int(parts[1])
        pace = f"{minutes}:{seconds:02d}"
        context.user_data["search_pace_min"] = pace
    except (ValueError, IndexError):
        await update.message.reply_text(
            "❌ Неверный формат. Укажите ММ:СС или «Любой»:"
        )
        return SEARCH_PACE_MIN

    await update.message.reply_text(
        "🔍 Укажите максимальный темп (ММ:СС) или «Любой»:"
    )
    return SEARCH_PACE_MAX


async def search_pace_max(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Максимальный темп"""
    text = update.message.text.strip()

    if text.lower() == "любой":
        context.user_data["search_pace_max"] = ""
    else:
        try:
            parts = text.split(":")
            if len(parts) != 2:
                raise ValueError()
            minutes = int(parts[0])
            seconds = int(parts[1])
            context.user_data["search_pace_max"] = f"{minutes}:{seconds:02d}"
        except (ValueError, IndexError):
            await update.message.reply_text("❌ Неверный формат. Укажите ММ:СС или «Любой»:")
            return SEARCH_PACE_MAX

    return await perform_search(update, context)


async def perform_search(update, context):
    """Выполнение поиска в PostgreSQL и вывод результатов"""
    user_id = update.effective_user.id

    search_gender = context.user_data.get("search_gender", "any")
    search_city = context.user_data.get("search_city", "")
    search_distance = context.user_data.get("search_distance", "")
    search_pace_min = context.user_data.get("search_pace_min", "")
    search_pace_max = context.user_data.get("search_pace_max", "")

    results = await db.search_runners(
        exclude_telegram_id=user_id,
        gender=search_gender,
        city=search_city if search_city else None,
        distance=search_distance if search_distance else None,
        pace_min=search_pace_min if search_pace_min else None,
        pace_max=search_pace_max if search_pace_max else None,
    )

    await db.save_search_history(
        telegram_id=user_id,
        gender_filter=search_gender,
        city_filter=search_city,
        distance_filter=search_distance,
        pace_min=search_pace_min,
        pace_max=search_pace_max,
        results_count=len(results),
    )

    if not results:
        text = "😔 К сожалению, напарники не найдены.\n\nПопробуй изменить фильтры: /search"
    else:
        text = f"✅ *Найдено напарников: {len(results)}*\n\n"
        for i, runner in enumerate(results[:10], 1):
            text += format_runner_card(runner, i) + "\n\n"
        if len(results) > 10:
            text += f"_...и ещё {len(results) - 10}_\n\n"

    buttons = []
    for runner in results[:5]:
        runner_name = runner["first_name"]
        fav_status = "❤️" if await db.is_favorite(user_id, runner["telegram_id"]) else "🤍"

        if runner.get("username"):
            buttons.append([
                InlineKeyboardButton(
                    f"{fav_status} Написать {runner_name} (@{runner['username']})",
                    url=f"https://t.me/{runner['username']}"
                ),
            ])
        else:
            buttons.append([
                InlineKeyboardButton(
                    f"{fav_status} {runner_name}",
                    callback_data=f"contact_{runner['telegram_id']}"
                ),
            ])

    buttons.append([InlineKeyboardButton("🔍 Новый поиск", callback_data="search")])
    buttons.append([InlineKeyboardButton("🏠 Главное меню", callback_data="start")])

    reply_markup = InlineKeyboardMarkup(buttons)

    if update.callback_query:
        await update.callback_query.edit_message_text(text, reply_markup=reply_markup, parse_mode="Markdown")
    else:
        await update.message.reply_text(text, reply_markup=reply_markup, parse_mode="Markdown")

    return ConversationHandler.END


# ==================== ПРОФИЛЬ ====================

async def profile(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показать профиль пользователя"""
    user_data = await db.get_runner(update.effective_user.id)

    if not user_data:
        await update.message.reply_text(
            "❌ Вы ещё не зарегистрированы!\nНажмите /register для регистрации.",
            reply_markup=InlineKeyboardMarkup(
                [[InlineKeyboardButton("📝 Зарегистрироваться", callback_data="register")]]
            ),
        )
        return

    age = calculate_age(user_data["birth_date"])
    gender_emoji = "🏃‍♂️" if user_data["gender"] == "male" else "🏃‍♀️"

    text = (
        f"👤 *Ваш профиль*\n\n"
        f"{gender_emoji} *Имя:* {user_data['first_name']}\n"
        f"🎂 *Возраст:* {age} лет\n"
        f"📍 *Город:* {user_data['city']}\n"
        f"🏁 *Дистанция:* {user_data['distance']}\n"
        f"⚡ *Темп:* {user_data['pace']} мин/км\n"
        f"📅 *Зарегистрирован:* {user_data['created_at'].strftime('%d.%m.%Y %H:%M')}\n\n"
        f"💾 Данные в PostgreSQL (ID: {user_data['id']})"
    )

    await update.message.reply_text(
        text,
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🔍 Найти напарника", callback_data="search")],
            [InlineKeyboardButton("✏️ Обновить данные", callback_data="reregister")],
        ]),
        parse_mode="Markdown",
    )


# ==================== ИЗБРАННОЕ ====================

async def favorites(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показать избранных напарников"""
    user_id = update.effective_user.id
    favs = await db.get_favorites(user_id)

    if not favs:
        text = "❤️ *Избранные напарники*\n\nСписок пуст. Найди напарника и добавь в избранное!"
        await update.message.reply_text(
            text,
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🔍 Найти напарника", callback_data="search")],
            ]),
            parse_mode="Markdown",
        )
        return

    text = f"❤️ *Избранные напарники ({len(favs)})*\n\n"
    buttons = []

    for runner in favs:
        text += format_runner_card(runner) + "\n\n"
        if runner.get("username"):
            buttons.append([
                InlineKeyboardButton(
                    f"💬 {runner['first_name']}",
                    url=f"https://t.me/{runner['username']}"
                )
            ])

    buttons.append([InlineKeyboardButton("🔍 Найти ещё", callback_data="search")])

    await update.message.reply_text(
        text,
        reply_markup=InlineKeyboardMarkup(buttons),
        parse_mode="Markdown",
    )


# ==================== ИСТОРИЯ ПОИСКОВ ====================

async def search_history(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показать историю поисков"""
    user_id = update.effective_user.id
    history = await db.get_search_history(user_id)

    if not history:
        await update.message.reply_text(
            "📋 *История поисков*\n\nПока пусто. Начни поиск: /search",
            parse_mode="Markdown",
        )
        return

    text = "📋 *История поисков*\n\n"
    for i, search in enumerate(history, 1):
        text += (
            f"{i}. 🕐 {search['created_at'].strftime('%d.%m %H:%M')}\n"
            f"   👤 {search['gender_filter'] or 'любой'} | "
            f"📍 {search['city_filter'] or '—'} | "
            f"🏁 {search['distance_filter'] or '—'} | "
            f"Результатов: {search['results_count']}\n\n"
        )

    await update.message.reply_text(
        text,
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🔍 Новый поиск", callback_data="search")],
        ]),
        parse_mode="Markdown",
    )


# ==================== УДАЛЕНИЕ ====================

async def delete_profile(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Удаление профиля из PostgreSQL"""
    user_id = update.effective_user.id
    deleted = await db.delete_runner(user_id)

    if deleted:
        await update.message.reply_text(
            "✅ Ваш профиль удалён.\n"
            "Вы можете зарегистрироваться заново: /register"
        )
    else:
        await update.message.reply_text("❌ У Вас нет зарегистрированного профиля.")


# ==================== ОБРАБОТКА КНОПОК ====================

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка inline-кнопок.

    ВНИМАНИЕ: register и reregister здесь НЕ обрабатываются — они ловятся
    ConversationHandler(register_conv) через entry_points. Это гарантирует,
    что «Обновить данные» полноценно запускает диалог регистрации.
    """
    query = update.callback_query
    data = query.data

    if data == "search":
        return await search_start(update, context)

    elif data == "profile":
        await query.answer()
        user_data = await db.get_runner(query.from_user.id)
        if not user_data:
            await query.edit_message_text(
                "❌ Вы ещё не зарегистрированы!",
                reply_markup=InlineKeyboardMarkup(
                    [[InlineKeyboardButton("📝 Зарегистрироваться", callback_data="register")]]
                ),
            )
        else:
            age = calculate_age(user_data["birth_date"])
            gender_emoji = "🏃‍♂️" if user_data["gender"] == "male" else "🏃‍♀️"
            await query.edit_message_text(
                f"👤 *Ваш профиль*\n\n"
                f"{gender_emoji} *Имя:* {user_data['first_name']}\n"
                f"🎂 *Возраст:* {age} лет\n"
                f"📍 *Город:* {user_data['city']}\n"
                f"🏁 *Дистанция:* {user_data['distance']}\n"
                f"⚡ *Темп:* {user_data['pace']} мин/км\n\n"
                f"💾 PostgreSQL ID: {user_data['id']}",
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton("🔍 Найти напарника", callback_data="search")],
                    [InlineKeyboardButton("✏️ Обновить данные", callback_data="reregister")],
                    [InlineKeyboardButton("🏠 Главное меню", callback_data="start")],
                ]),
                parse_mode="Markdown",
            )

    elif data == "favorites":
        await query.answer()
        favs = await db.get_favorites(query.from_user.id)
        if not favs:
            await query.edit_message_text(
                "❤️ Избранных напарников пока нет.\nНайди напарника через поиск!",
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton("🔍 Найти напарника", callback_data="search")],
                    [InlineKeyboardButton("🏠 Главное меню", callback_data="start")],
                ]),
            )
        else:
            text = f"❤️ *Избранные ({len(favs)})*\n\n"
            for runner in favs[:5]:
                text += format_runner_card(runner) + "\n\n"
            await query.edit_message_text(
                text,
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton("🔍 Найти ещё", callback_data="search")],
                    [InlineKeyboardButton("🏠 Главное меню", callback_data="start")],
                ]),
                parse_mode="Markdown",
            )

    elif data == "help":
        await query.answer()
        await query.edit_message_text(
            "📋 *Помощь*\n\n"
            "/start — Главное меню\n"
            "/register — Регистрация\n"
            "/search — Поиск напарника\n"
            "/profile — Мой профиль\n"
            "/favorites — Избранные\n"
            "/history — История поисков\n"
            "/delete — Удалить данные\n"
            "/help — Эта справка\n\n"
            "🗄️ Данные: PostgreSQL",
            reply_markup=InlineKeyboardMarkup(
                [[InlineKeyboardButton("🏠 Главное меню", callback_data="start")]]
            ),
            parse_mode="Markdown",
        )

    elif data == "start":
        await query.answer()
        count = await db.get_runners_count()
        keyboard = [
            [InlineKeyboardButton("📝 Зарегистрироваться", callback_data="register")],
            [InlineKeyboardButton("🔍 Найти напарника", callback_data="search")],
            [InlineKeyboardButton("❤️ Избранное", callback_data="favorites")],
            [InlineKeyboardButton("👤 Мой профиль", callback_data="profile")],
        ]
        await query.edit_message_text(
            f"🏃‍♂️ *RunBuddy*\n\n👥 Бегунов в базе: *{count}*\n\nВыберите действие:",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="Markdown",
        )

    elif data.startswith("fav_"):
        await query.answer()
        target_id = int(data.replace("fav_", ""))
        user_id = query.from_user.id

        if await db.is_favorite(user_id, target_id):
            await db.remove_favorite(user_id, target_id)
            await query.answer("Удалён из избранного", show_alert=True)
        else:
            await db.add_favorite(user_id, target_id)
            await query.answer("Добавлен в избранное ❤️", show_alert=True)

    elif data.startswith("contact_"):
        await query.answer()
        target_id = int(data.replace("contact_", ""))
        target = await db.get_runner(target_id)
        if target and target.get("username"):
            await query.edit_message_text(
                f"💬 Для связи с *{target['first_name']}* перейди по ссылке:\n\n"
                f"https://t.me/{target['username']}",
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton("🔍 Новый поиск", callback_data="search")],
                ]),
                parse_mode="Markdown",
            )
        else:
            await query.edit_message_text(
                "❌ У пользователя нет публичного username.",
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton("🔍 Новый поиск", callback_data="search")],
                ]),
            )


# ==================== ОТМЕНА ====================

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Отмена текущего действия"""
    await update.message.reply_text(
        "❌ Действие отменено.",
        reply_markup=InlineKeyboardMarkup(
            [[InlineKeyboardButton("🏠 Главное меню", callback_data="start")]]
        ),
    )
    return ConversationHandler.END


# ==================== ЗАПУСК БОТА ====================

async def post_init(application: Application):
    """Действия после инициализации бота"""
    await db.init_db()


async def post_shutdown(application: Application):
    """Действия при остановке бота"""
    await db.close_db()


def main():
    """Запуск бота"""
    app = Application.builder().token(BOT_TOKEN).build()

    # Conversation handler для регистрации
    # ВАЖНО: reregister теперь тоже entry_point — это и есть фикс бага
    # Conversation handler для регистрации
    register_conv = ConversationHandler(
        entry_points=[
            CommandHandler("register", register_start),
            CallbackQueryHandler(register_start, pattern="^register$"),
            CallbackQueryHandler(reregister_start, pattern="^reregister$"),
        ],
        states={
            GENDER: [CallbackQueryHandler(register_gender)],
            BIRTH_DATE: [MessageHandler(filters.TEXT & ~filters.COMMAND, register_birth_date)],
            CITY: [MessageHandler(filters.TEXT & ~filters.COMMAND, register_city)],
            DISTANCE: [MessageHandler(filters.TEXT & ~filters.COMMAND, register_distance)],
            PACE: [MessageHandler(filters.TEXT & ~filters.COMMAND, register_pace)],
        },
        fallbacks=[
            CommandHandler("cancel", cancel),
            # ФИКС: перехватываем нажатия, если пользователь кликнул кнопку меню в середине другого шага
            CallbackQueryHandler(register_start, pattern="^register$"),
            CallbackQueryHandler(reregister_start, pattern="^reregister$"),
        ],
    )

    # Conversation handler для поиска
    search_conv = ConversationHandler(
        entry_points=[
            CommandHandler("search", search_start),
            CallbackQueryHandler(search_start, pattern="^search$"),
        ],
        states={
            SEARCH_GENDER: [CallbackQueryHandler(search_gender)],
            SEARCH_CITY: [MessageHandler(filters.TEXT & ~filters.COMMAND, search_city)],
            SEARCH_DISTANCE: [MessageHandler(filters.TEXT & ~filters.COMMAND, search_distance)],
            SEARCH_PACE_MIN: [MessageHandler(filters.TEXT & ~filters.COMMAND, search_pace_min)],
            SEARCH_PACE_MAX: [MessageHandler(filters.TEXT & ~filters.COMMAND, search_pace_max)],
        },
        fallbacks=[
            CommandHandler("cancel", cancel),
            # ФИКС: аналогично для поиска, чтобы кнопка "Найти напарника" сбрасывала зависший поиск
            CallbackQueryHandler(search_start, pattern="^search$"),
        ],
    )
    # Порядок важен: conversation handlers — раньше button_handler,
    # чтобы register / reregister / search перехватывались диалогами.
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("profile", profile))
    app.add_handler(CommandHandler("delete", delete_profile))
    app.add_handler(CommandHandler("favorites", favorites))
    app.add_handler(CommandHandler("history", search_history))
    app.add_handler(register_conv)
    app.add_handler(search_conv)
    app.add_handler(CallbackQueryHandler(button_handler))

    # Хуки для PostgreSQL
    app.post_init = post_init
    app.post_shutdown = post_shutdown

    print("🏃‍♂️ RunBuddy бот запущен!")
    print("🗄️ Подключение к PostgreSQL...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()