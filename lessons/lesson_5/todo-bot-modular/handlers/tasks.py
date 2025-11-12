from aiogram import Router, F
from aiogram.types import Message

from services import TaskService, StateService
from keyboards.reply import get_cancel_keyboard, get_main_keyboard
from keyboards.inline import get_tasks_keyboard

# Создаем роутер для работы с задачами
tasks_router = Router()

# Константы состояний
STATE_ADDING_TASK = "adding_task"

# ОБРАБОТЧИКИ КОНКРЕТНЫХ КНОПОК (должны быть первыми!)

@tasks_router.message(F.text == "📝 Добавить задачу")
async def add_task_prompt(message: Message):
    """Запрос текста новой задачи"""
    user_id = message.from_user.id
    
    # Устанавливаем состояние "добавление задачи"
    StateService.set_user_state(user_id, STATE_ADDING_TASK)
    
    await message.answer(
        "Введите текст новой задачи:",
        reply_markup=get_cancel_keyboard()
    )

@tasks_router.message(F.text == "❌ Отмена")
async def cancel_operation(message: Message):
    """Обработчик отмены операции"""
    user_id = message.from_user.id
    
    # Очищаем состояние пользователя
    StateService.clear_user_state(user_id)
    
    await message.answer(
        "❌ Операция отменена",
        reply_markup=get_main_keyboard()
    )

@tasks_router.message(F.text == "📋 Мои задачи")
async def show_tasks(message: Message):
    """Показать все задачи пользователя"""
    user_id = message.from_user.id
    tasks = TaskService.get_tasks(user_id)
    
    if not tasks:
        await message.answer("📝 У вас пока нет задач!", reply_markup=get_main_keyboard())
        return
    
    keyboard = get_tasks_keyboard(tasks)
    await message.answer("📋 Ваши задачи:", reply_markup=keyboard)

@tasks_router.message(F.text == "🗑️ Удалить задачу")
async def delete_task_prompt(message: Message):
    """Показать задачи для удаления"""
    user_id = message.from_user.id
    tasks = TaskService.get_tasks(user_id)
    
    if not tasks:
        await message.answer("📝 У вас нет задач для удаления!", reply_markup=get_main_keyboard())
        return
    
    keyboard = get_tasks_keyboard(tasks)
    await message.answer("🗑️ Выберите задачу для удаления:", reply_markup=keyboard)

@tasks_router.message(F.text == "ℹ️ Помощь")
async def show_help(message: Message):
    """Показать справку"""
    await message.answer("Используйте команду /help для подробной справки", reply_markup=get_main_keyboard())

# ОБЩИЙ ОБРАБОТЧИК ТЕКСТА (должен быть последним!)

@tasks_router.message(F.text)
async def handle_text(message: Message):
    """Обработчик всех текстовых сообщений, которые не попали в другие обработчики"""
    user_id = message.from_user.id
    text = message.text.strip()
    
    # Проверяем состояние пользователя
    if StateService.is_user_in_state(user_id, STATE_ADDING_TASK):
        # Пользователь добавляет задачу
        await process_new_task(message, user_id, text)
    else:
        # Пользователь не в состоянии добавления - показываем подсказку
        await message.answer(
            "Используйте кнопки меню для управления задачами",
            reply_markup=get_main_keyboard()
        )

async def process_new_task(message: Message, user_id: int, task_text: str):
    """Обработать новую задачу"""
    # Проверяем что текст не пустой
    if not task_text:
        await message.answer("❌ Текст задачи не может быть пустым! Попробуйте еще раз:")
        return
    
    # Проверяем что это не команда меню
    menu_commands = ["📝 Добавить задачу", "📋 Мои задачи", "🗑️ Удалить задачу", "ℹ️ Помощь", "❌ Отмена"]
    if task_text in menu_commands:
        await message.answer("❌ Пожалуйста, завершите добавление задачи или нажмите 'Отмена'")
        return
    
    # Добавляем задачу через сервис
    task = TaskService.add_task(user_id, task_text)
    
    # Очищаем состояние
    StateService.clear_user_state(user_id)
    
    await message.answer(
        f"✅ Задача '{task_text}' добавлена!",
        reply_markup=get_main_keyboard()
    )