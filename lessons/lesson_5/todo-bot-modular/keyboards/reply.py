from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

# Остальной код без изменений
def get_main_keyboard():
    """Главное меню бота-задачника"""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📝 Добавить задачу"), KeyboardButton(text="📋 Мои задачи")],
            [KeyboardButton(text="🗑️ Удалить задачу"), KeyboardButton(text="ℹ️ Помощь")]
        ],
        resize_keyboard=True
    )

def get_cancel_keyboard():
    """Клавиатура для отмены операции"""
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="❌ Отмена")]],
        resize_keyboard=True
    )