import os
import logging
from dotenv import load_dotenv
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
import asyncio

load_dotenv()

logging.basicConfig(level=logging.INFO)

BOT_TOKEN = os.getenv('BOT_TOKEN')
ADMIN_ID = os.getenv('ADMIN_ID')

if not BOT_TOKEN:
    logging.error("Bot_token is not found in env file!")
    exit(1)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer("🎉 Hello! This is my educational bot")

@dp.message(Command("info"))
async def cmd_info(message: types.Message):
    await message.answer("Info")

@dp.message(F.text == "hello")
async def cmd_hello(message: types.Message):
    user_name = message.from_user.first_name
    await message.answer(f"Hello {user_name}!") 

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
