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

user_galleries = {} 

# ======================================================================================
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


# =================== Reply Keyboard ==================
keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="Upload photo"), KeyboardButton(text="View gallery")],
        [KeyboardButton(text="Download photo"), KeyboardButton(text="Delete photo")]
    ],
    resize_keyboard=True
)


@dp.message(F.text == "Upload photo")
async def upload(message: types.Message):
    await message.answer("Send me your photo")

@dp.message(F.photo)
async def handle_photo(message: types.Message):
    user_id = message.from_user.id
    photo_id = message.photo[-1].file_id
    
    if user_id not in user_galleries:
        user_galleries[user_id] = {"photos": [], "current_index": 0}
    
    user_galleries[user_id]["photos"].append(photo_id)
    await message.answer("Фото добавлено в галерею!")


@dp.message(F.text == "View gallery")
async def view(message: types.Message):
    user_id = message.from_user.id
    
    # Проверяем есть ли фото у пользователя
    if user_id not in user_galleries or not user_galleries[user_id]["photos"]:
        await message.answer("📭 Ваша галерея пуста! Загрузите фото сначала.")
        return
    
    # Показываем первое фото
    gallery = user_galleries[user_id]
    current_photo_id = gallery["photos"][gallery["current_index"]]
    
    keyboard = get_gallery_keyboard(gallery["current_index"], len(gallery["photos"]))
    await message.answer_photo(
        photo=current_photo_id,
        caption=f"Фото {gallery['current_index'] + 1} из {len(gallery['photos'])}",
        reply_markup=keyboard
    )

def get_gallery_keyboard(current_index: int, total_photos: int):
    buttons = []
    
    # Кнопка "Назад" если есть предыдущие фото
    if current_index > 0:
        buttons.append(InlineKeyboardButton(text="⬅️ Назад", callback_data="gallery_prev"))
    
    # Номер текущего фото
    buttons.append(InlineKeyboardButton(text=f"{current_index + 1}/{total_photos}", callback_data="ignore"))
    
    # Кнопка "Вперед" если есть следующие фото
    if current_index < total_photos - 1:
        buttons.append(InlineKeyboardButton(text="➡️ Вперед", callback_data="gallery_next"))
    
    # Кнопка удаления
    if total_photos > 0:
        buttons.append(InlineKeyboardButton(text="❌ Удалить", callback_data="gallery_delete"))
    
    return InlineKeyboardMarkup(inline_keyboard=[buttons])

@dp.callback_query(F.data == "gallery_prev")
async def gallery_prev(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    gallery = user_galleries[user_id]
    
    # Переходим к предыдущему фото
    gallery["current_index"] -= 1
    current_photo_id = gallery["photos"][gallery["current_index"]]
    
    keyboard = get_gallery_keyboard(gallery["current_index"], len(gallery["photos"]))
    await callback.message.edit_media(
        types.InputMediaPhoto(media=current_photo_id),
        reply_markup=keyboard
    )
    await callback.answer()

@dp.callback_query(F.data == "gallery_next")
async def gallery_next(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    gallery = user_galleries[user_id]
    
    # Переходим к следующему фото
    gallery["current_index"] += 1
    current_photo_id = gallery["photos"][gallery["current_index"]]
    
    keyboard = get_gallery_keyboard(gallery["current_index"], len(gallery["photos"]))
    await callback.message.edit_media(
        types.InputMediaPhoto(media=current_photo_id),
        reply_markup=keyboard
    )
    await callback.answer()

@dp.callback_query(F.data == "gallery_delete")
async def gallery_delete(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    gallery = user_galleries[user_id]
    
    # Удаляем текущее фото
    deleted_photo_index = gallery["current_index"]
    gallery["photos"].pop(deleted_photo_index)
    
    # Корректируем индекс если нужно
    if gallery["current_index"] >= len(gallery["photos"]):
        gallery["current_index"] = max(0, len(gallery["photos"]) - 1)
    
    if gallery["photos"]:
        # Показываем следующее фото
        current_photo_id = gallery["photos"][gallery["current_index"]]
        keyboard = get_gallery_keyboard(gallery["current_index"], len(gallery["photos"]))
        await callback.message.edit_media(
            types.InputMediaPhoto(media=current_photo_id),
            reply_markup=keyboard
        )
        await callback.answer("Фото удалено!")
    else:
        # Галерея пуста
        await callback.message.delete()
        await callback.message.answer("🗑️ Все фото удалены! Галерея пуста.")
        await callback.answer()

@dp.callback_query(F.data == "ignore")
async def ignore_callback(callback: types.CallbackQuery):
    await callback.answer()  # Просто убираем часики


@dp.message(F.text == "Download photo")
async def download(message: types.Message):
    await message.answer("")


@dp.message(F.text == "Delete photo")
async def delete(message: types.Message):
    await message.answer("")





# ===========================================================================
@dp.message(F.text)
async def unknown_message(message: types.Message):
    await message.answer("Unknown command")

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
