from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message

from keyboards.reply import get_main_keyboard

# Создаем роутер для команд
commands_router = Router()

@commands_router.message(Command("start"))
async def cmd_start(message: Message):
    """Обработчик команды /start"""
    keyboard = get_main_keyboard()
    await message.answer(
        "📝 Добро пожаловать в бот-задачник!\n"
        "Используйте кнопки ниже для управления задачами.",
        reply_markup=keyboard
    )

@commands_router.message(Command("help"))
async def cmd_help(message: Message):
    """Обработчик команды /help"""
    help_text = """
🤖 Помощь по боту-задачнику:

📝 Добавить задачу - создать новую задачу
📋 Мои задачи - посмотреть и управлять задачами
🗑️ Удалить задачу - выбрать задачу для удаления

💡 Просто используйте кнопки меню!
"""
    await message.answer(help_text)

@commands_router.message(Command("stats"))
async def cmd_stats(message: Message):
    """Обработчик команды /stats"""
    from services import TaskService
    
    user_id = message.from_user.id
    total_tasks = TaskService.get_task_count(user_id)  # Статический метод класса
    completed_tasks = TaskService.get_completed_count(user_id)
    
    stats_text = f"""
📊 Ваша статистика:

Всего задач: {total_tasks}
Выполнено: {completed_tasks}
Осталось: {total_tasks - completed_tasks}
"""
    await message.answer(stats_text)