import os
import logging
from dotenv import load_dotenv
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
import asyncio
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext

load_dotenv()

logging.basicConfig(level=logging.INFO)

BOT_TOKEN = os.getenv('BOT_TOKEN')
ADMIN_ID = os.getenv('ADMIN_ID')

if not BOT_TOKEN:
    logging.error("Bot_token is not found in env file!")
    exit(1)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

class Anketa(StatesGroup):
    choosing_name = State()
    choosing_age = State()
    choosing_city = State()
    choosing_degree = State()
    confirmation = State()

# ================= Commands ====================
@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer("🎉 Hello! This is my educational bot", reply_markup=keyboard)

@dp.message(Command("info"))
@dp.message(F.text == "info")
async def cmd_info(message: types.Message):
    await message.answer("Info")

@dp.message(F.text == "hello")
async def cmd_hello(message: types.Message):
    user_name = message.from_user.first_name
    await message.answer(f"Hello {user_name}!") 

@dp.message(Command("site"))
@dp.message(F.text == "🌐 Сайт")
async def show_site(message: types.Message):
    await message.answer("Наш сайт: https://google.com")

# ======================================================

# =================== Reply Keyboard ==================
keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="📝 Создать анкету")],
        [KeyboardButton(text="🌐 Сайт"), KeyboardButton(text="ℹ️ Помощь")]
    ],
    resize_keyboard=True
)

@dp.message(F.text == "ℹ️ Помощь")
async def show_help(message: types.Message):
    await message.answer("Помощь по использованию бота-задачника")

@dp.message(F.text == "📝 Создать анкету")
async def create_anketa(message: types.Message, state: FSMContext):
    await message.answer("Введите ваше имя:")
    await state.set_state(Anketa.choosing_name)

@dp.message(Anketa.choosing_name)
async def validate_name(message: types.Message, state: FSMContext):
    text = message.text.strip()
    
    if not text or len(text) < 2:
        await message.answer("❌ Имя должно содержать хотя бы 2 символа! Попробуйте еще раз:")
        return
    
    if len(text) > 50:
        await message.answer("❌ Имя слишком длинное! Попробуйте еще раз:")
        return
    
    await state.update_data(name=text)
    await message.answer("Введите ваше возраст:")
    await state.set_state(Anketa.choosing_age)

@dp.message(Anketa.choosing_age)
async def process_age(message: types.Message, state: FSMContext):
    if not message.text.isdigit():
        await message.answer("❌ Возраст должен быть числом! Попробуйте еще раз:")
        return
    
    age = int(message.text)
    if age < 1 or age > 120:
        await message.answer("❌ Введите реальный возраст!")
        return
    
    await state.update_data(age=age)
    await message.answer("Введите ваш город:")
    await state.set_state(Anketa.choosing_city)

@dp.message(Anketa.choosing_city)
async def validate_city(message: types.Message, state: FSMContext):
    text = message.text.strip()
    
    if not text or len(text) < 2:
        await message.answer("❌ Название города должно содержать хотя бы 2 символа! Попробуйте еще раз:")
        return
    
    if len(text) > 50:
        await message.answer("❌ Название города слишком длинное! Попробуйте еще раз:")
        return
    
    await state.update_data(city=text)
    await state.set_state(Anketa.choosing_degree)

    await message.answer("Выбери свой уровень в программировании: ",reply_markup=inline_kb)

# ========================================================

# ==================== Inline ==========================
inline_kb = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="👶 Начинающий", callback_data="level_beginner")],
        [InlineKeyboardButton(text="💪 Средний", callback_data="level_intermediate")],
        [InlineKeyboardButton(text="🔥 Продвинутый", callback_data="level_advanced")]
    ]
)

@dp.callback_query(F.data.startswith("level_"))
async def process_degree(callback: types.CallbackQuery, state: FSMContext):
    level = callback.data.split("_")[1]
    await state.update_data(degree=level)
    await state.set_state(Anketa.confirmation)
    await callback.answer("Уровень сохранен!")
    
    # ПРОСТО ВЫЗЫВАЕМ обработчик подтверждения
    await confirm_handler(callback.message, state)

# Переименуем обработчик чтобы не было конфликта
async def confirm_handler(message: types.Message, state: FSMContext):
    data = await state.get_data()
    
    level_translation = {
        "beginner": "👶 Начинающий",
        "intermediate": "💪 Средний", 
        "advanced": "🔥 Продвинутый"
    }
    level_text = level_translation.get(data['degree'], data['degree'])
    
    confirmation_text = f"""
✅ Проверьте ваши данные:

👤 Имя: {data['name']}
🎂 Возраст: {data['age']}
🏙️ Город: {data['city']}
💻 Уровень: {level_text}

Все верно?
"""
    await message.answer(confirmation_text, reply_markup=confirm_kb)

# Обработчик состояния оставляем как есть
@dp.message(Anketa.confirmation)
async def confirm(message: types.Message, state: FSMContext):
    await confirm_handler(message, state)

confirm_kb = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="✅ Подтвердить", callback_data="confirm_yes")],
        [InlineKeyboardButton(text="❌ Отменить", callback_data="confirm_no")]
    ]
)

@dp.callback_query(F.data == "confirm_yes")
async def confirm_yes(callback: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    
    # Здесь можно сохранить данные в БД, отправить администратору и т.д.
    await callback.message.edit_text(
        f"🎉 Анкета сохранена! Спасибо, {data['name']}!\n"
        f"Мы записали ваши данные."
    )
    await state.clear()
    await callback.answer()

@dp.callback_query(F.data == "confirm_no")
async def confirm_no(callback: types.CallbackQuery, state: FSMContext):
    await callback.message.edit_text("❌ Анкета отменена.")
    await state.clear()
    await callback.answer()

# ===================== Default ==================
@dp.message(F.text)
async def unknown_message(message: types.Message):
    await message.answer("Unknown command")

# ===================== Main ===========================
async def main():
    try:
        logging.info("Бот запускается...")
        await dp.start_polling(bot)
    except KeyboardInterrupt:
        print("\n⏹️  Получен сигнал остановки...")
    finally:
        print("🔒 Закрываем соединения...")
        await bot.session.close()
        print("✅ Бот успешно остановлен!")

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n✅ Принудительная остановка")
