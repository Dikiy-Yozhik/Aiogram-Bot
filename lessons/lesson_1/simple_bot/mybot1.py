from dotenv import load_dotenv
import logging
import os
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
import asyncio

load_dotenv()

logging.basicConfig(level=logging.INFO)

BOT_TOKEN = os.getenv('BOT_TOKEN')
ADMIN_ID = os.getenv('ADMIN_ID')

if not BOT_TOKEN:
    print("Bot_token is not found in env file!")
    exit(1)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer("Hello! This is my educational bot")

@dp.message(Command("skills"))
async def cmd_skills(message: types.Message):
    text = f'''
    My skills:
    - Python
    - Go
    - C/C++
    - Java
    - Docker
    - Postgres
    '''
    await message.answer(text)

@dp.message(Command("projects"))
async def cmd_projects(message: types.Message):
    await message.answer("You can watch my projects on https://github.com/Dikiy-Yozhik")

@dp.message(Command("contact"))
async def cmd_contact(message: types.Message):
    text = f'''
    You can find me in:
    - Telegram (@fghjkl)
    - VK (@ghjkl)
    - Whatsapp (+7 900 000 00 00)
    '''
    await message.answer(text)

@dp.message(Command("help"))
async def cmd_help(message: types.Message):
    text = """
🆘 *Помощь по боту*

*Команды:*
/start - приветствие
/skills - мои навыки
/projects - мои проекты  
/contact - контакты
/help - эта справка

*Текстовые команды:*
"hello" - персональное приветствие
"""
    await message.answer(text, parse_mode="Markdown")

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
