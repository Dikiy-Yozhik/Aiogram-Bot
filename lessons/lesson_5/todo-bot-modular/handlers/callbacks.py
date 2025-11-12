from aiogram import Router, F
from aiogram.types import CallbackQuery

from services import TaskService  # Импортируем класс
from keyboards.inline import get_tasks_keyboard, get_confirmation_keyboard

# Создаем роутер для callback'ов
callbacks_router = Router()

@callbacks_router.callback_query(F.data.startswith("toggle_"))
async def toggle_task(callback: CallbackQuery):
    """Переключить статус выполнения задачи"""
    user_id = callback.from_user.id
    task_id = int(callback.data.split("_")[1])
    
    task = TaskService.toggle_task(user_id, task_id)  # Статический метод класса
    if task:
        status = "✅ выполнена" if task.done else "↩️ возвращена в работу"
        await callback.answer(f"Задача {status}!")
        
        # Обновляем список задач
        tasks = TaskService.get_tasks(user_id)
        keyboard = get_tasks_keyboard(tasks)
        await callback.message.edit_reply_markup(reply_markup=keyboard)
    else:
        await callback.answer("Задача не найдена!")

@callbacks_router.callback_query(F.data.startswith("delete_"))
async def delete_task_prompt(callback: CallbackQuery):
    """Запрос подтверждения удаления"""
    task_id = int(callback.data.split("_")[1])
    
    keyboard = get_confirmation_keyboard(task_id)
    await callback.message.answer(
        "❓ Вы уверены что хотите удалить эту задачу?",
        reply_markup=keyboard
    )
    await callback.answer()

@callbacks_router.callback_query(F.data.startswith("confirm_delete_"))
async def confirm_delete(callback: CallbackQuery):
    """Подтверждение удаления задачи"""
    user_id = callback.from_user.id
    task_id = int(callback.data.split("_")[2])
    
    if TaskService.delete_task(user_id, task_id):  # Статический метод класса
        await callback.message.edit_text("🗑️ Задача удалена!")
        await callback.answer("Задача удалена!")
    else:
        await callback.answer("Задача не найдена!")

@callbacks_router.callback_query(F.data == "cancel_delete")
async def cancel_delete(callback: CallbackQuery):
    """Отмена удаления"""
    await callback.message.delete()
    await callback.answer("Удаление отменено")

@callbacks_router.callback_query(F.data == "ignore")
async def ignore_callback(callback: CallbackQuery):
    """Игнорирование ненужных нажатий"""
    await callback.answer()