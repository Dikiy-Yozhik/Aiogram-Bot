import os
import logging
from dotenv import load_dotenv
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
import asyncio
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton

load_dotenv()

logging.basicConfig(level=logging.INFO)

BOT_TOKEN = os.getenv('BOT_TOKEN')
ADMIN_ID = os.getenv('ADMIN_ID')

if not BOT_TOKEN:
    logging.error("Bot_token is not found in env file!")
    exit(1)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

user_tasks = {}  
user_waiting_for_task = {} 

# ================== Команды =====================
@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer(
        "🎉 Добро пожаловать! Выберите действие:",
        reply_markup=keyboard  
    )

@dp.message(Command("info"))
async def cmd_info(message: types.Message):
    await message.answer(
        "Понравился бот? Оцени его!",
        reply_markup=inline_kb  
    )

@dp.message(F.text == "hello")
async def cmd_hello(message: types.Message):
    user_name = message.from_user.first_name
    await message.answer(f"Hello {user_name}!")

# ==================================================

# =================== Reply Keyboard =======================
keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="📝 Добавить задачу"), KeyboardButton(text="📋 Список задач")],
        [KeyboardButton(text="🗑️ Удалить задачу"), KeyboardButton(text="ℹ️ Помощь")]
    ],
    resize_keyboard=True
)

@dp.message(F.text == "📝 Добавить задачу")
async def add_task_prompt(message: types.Message):
    user_id = message.from_user.id
    user_waiting_for_task[user_id] = True  
    await message.answer("Напиши задачу одним сообщением:")

@dp.message(F.text == "📋 Список задач")
async def show_tasks(message: types.Message):
    user_id = message.from_user.id
    
    if user_id not in user_tasks or not user_tasks[user_id]:
        await message.answer("📝 У вас пока нет задач!")
        return
    
    tasks_text = "📋 Ваши задачи:\n\n"
    keyboard_buttons = []
    
    for task in user_tasks[user_id]:
        status = "✅ " if task["done"] else "⏳ "
        tasks_text += f"{task['id']}. {status}{task['text']}\n"
        
        keyboard_buttons.append([
            InlineKeyboardButton(
                text=f"✅ Выполнено ({task['id']})", 
                callback_data=f"complete_{task['id']}"
            ),
            InlineKeyboardButton(
                text=f"🗑️ Удалить ({task['id']})", 
                callback_data=f"delete_{task['id']}"
            )
        ])
    
    keyboard_buttons.append([
        InlineKeyboardButton(text="🔄 Обновить список", callback_data="refresh_list")
    ])
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=keyboard_buttons)
    await message.answer(tasks_text, reply_markup=keyboard)

@dp.message(F.text == "🗑️ Удалить задачу")
async def delete_task_prompt(message: types.Message):
    user_id = message.from_user.id
    
    if user_id not in user_tasks or not user_tasks[user_id]:
        await message.answer("📝 У вас пока нет задач для удаления!")
        return
    
    tasks_text = "🗑️ Выберите задачу для удаления:\n\n"
    keyboard_buttons = []
    
    for task in user_tasks[user_id]:
        tasks_text += f"{task['id']}. {task['text']}\n"
        
        keyboard_buttons.append([
            InlineKeyboardButton(
                text=f"🗑️ Удалить ({task['id']})", 
                callback_data=f"delete_{task['id']}"
            )
        ])
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=keyboard_buttons)
    await message.answer(tasks_text, reply_markup=keyboard)

@dp.message(F.text == "ℹ️ Помощь")
async def show_help(message: types.Message):
    await message.answer("Помощь по использованию бота-задачника")

@dp.message(F.text)
async def add_task(message: types.Message):
    user_id = message.from_user.id
    
    if not user_waiting_for_task.get(user_id, False):
        await message.answer("Используйте кнопки или команды /start, /info")
        return  
    
    user_waiting_for_task[user_id] = False
    
    task_text = message.text
    
    if user_id not in user_tasks:
        user_tasks[user_id] = []
    
    task_id = len(user_tasks[user_id]) + 1
    user_tasks[user_id].append({
        "id": task_id,
        "text": task_text,
        "done": False
    })
    
    await message.answer(f"✅ Задача '{task_text}' добавлена!")

# ==================== Inline клавиатура ======================
inline_kb = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="👍 Нравится", callback_data="like")],
        [InlineKeyboardButton(text="👎 Не нравится", callback_data="dislike")],
        [InlineKeyboardButton(text="🌐 Сайт", url="https://google.com")]
    ]
)

@dp.callback_query(F.data == "like")
async def process_like(callback: types.CallbackQuery):
    await callback.answer("Спасибо за лайк!")
    await callback.message.answer("Ты поставил лайк! 👍")

@dp.callback_query(F.data == "dislike")
async def process_dislike(callback: types.CallbackQuery):
    await callback.answer("Жаль, что не понравилось :(")
    await callback.message.answer("Постараюсь стать лучше! 💪")

# ============================================================

# ================== Callbacks =====================
@dp.callback_query(F.data.startswith("complete_"))
async def complete_task(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    task_id = int(callback.data.split("_")[1])
    
    for task in user_tasks.get(user_id, []):
        if task["id"] == task_id:
            task["done"] = True
            break
    
    await callback.answer("Задача выполнена! ✅")
    await update_task_list(callback.message, user_id)

@dp.callback_query(F.data == "refresh_list")
async def refresh_list(callback: types.CallbackQuery):
    await callback.answer("Список обновлен!")
    await update_task_list(callback.message, callback.from_user.id)

@dp.callback_query(F.data.startswith("delete_"))
async def delete_task_callback(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    task_id = int(callback.data.split("_")[1])
    
    if user_id in user_tasks:
        user_tasks[user_id] = [t for t in user_tasks[user_id] if t["id"] != task_id]
    
    await callback.answer("Задача удалена! 🗑️")
    await update_task_list(callback.message, user_id)

# ===================================================

# ================== Util ======================
async def update_task_list(message: types.Message, user_id: int):
    """Обновляет список задач с кнопками"""
    if user_id not in user_tasks or not user_tasks[user_id]:
        await message.edit_text("📝 У вас пока нет задач!")
        return
    
    tasks_text = "📋 Ваши задачи:\n\n"
    keyboard_buttons = []
    
    for task in user_tasks[user_id]:
        status = "✅ " if task["done"] else "⏳ "
        tasks_text += f"{task['id']}. {status}{task['text']}\n"
        
        keyboard_buttons.append([
            InlineKeyboardButton(
                text=f"✅ Выполнено ({task['id']})", 
                callback_data=f"complete_{task['id']}"
            ),
            InlineKeyboardButton(
                text=f"🗑️ Удалить ({task['id']})", 
                callback_data=f"delete_{task['id']}"
            )
        ])
    
    keyboard_buttons.append([
        InlineKeyboardButton(text="🔄 Обновить список", callback_data="refresh_list")
    ])
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=keyboard_buttons)
    await message.edit_text(tasks_text, reply_markup=keyboard)

# =================================================

async def main():
    try:
        logging.info("Бот запускается...")
        await dp.start_polling(bot)
    except KeyboardInterrupt:
        print("\n⏹️ Получен сигнал остановки...")
    finally:
        print("🔒 Закрываем соединения...")
        await bot.session.close()
        print("✅ Бот успешно остановлен!")

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n✅ Принудительная остановка")
