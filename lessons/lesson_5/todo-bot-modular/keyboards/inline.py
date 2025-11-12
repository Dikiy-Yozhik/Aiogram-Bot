from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

# Остальной код без изменений
def get_tasks_keyboard(tasks, current_index=0):
    """Клавиатура для списка задач с навигацией"""
    buttons = []
    
    # Временно используем индексы вместо ID
    task_id = current_index  # Временное решение
    
    # Кнопки навигации
    nav_buttons = []
    if current_index > 0:
        nav_buttons.append(InlineKeyboardButton(text="⬅️ Назад", callback_data=f"nav_prev_{current_index}"))
    
    nav_buttons.append(InlineKeyboardButton(text=f"{current_index + 1}/{len(tasks)}", callback_data="ignore"))
    
    if current_index < len(tasks) - 1:
        nav_buttons.append(InlineKeyboardButton(text="➡️ Вперед", callback_data=f"nav_next_{current_index}"))
    
    if nav_buttons:
        buttons.append(nav_buttons)
    
    # Кнопки действий для текущей задачи
    action_buttons = [
        InlineKeyboardButton(
            text="✅ Выполнено",
            callback_data=f"toggle_{task_id}"
        ),
        InlineKeyboardButton(
            text="🗑️ Удалить", 
            callback_data=f"delete_{task_id}"
        )
    ]
    buttons.append(action_buttons)
    
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def get_confirmation_keyboard(task_id):
    """Клавиатура для подтверждения удаления"""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="✅ Да", callback_data=f"confirm_delete_{task_id}"),
                InlineKeyboardButton(text="❌ Нет", callback_data="cancel_delete")
            ]
        ]
    )