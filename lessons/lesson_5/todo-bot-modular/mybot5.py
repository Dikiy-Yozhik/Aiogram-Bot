import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

# Импортируем конфиг
from config import config

# Импортируем все роутеры из handlers
from handlers import commands_router, tasks_router, callbacks_router

async def main():
    """Основная функция запуска бота"""
    
    # Проверяем конфигурацию
    config.validate()
    
    # Настраиваем логирование
    logging.basicConfig(
        level=config.LOG_LEVEL,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    logger = logging.getLogger(__name__)
    
    # Создаем бота и диспетчер
    bot = Bot(token=config.BOT_TOKEN)
    
    # Для FSM используем MemoryStorage (позже заменим на Redis)
    storage = MemoryStorage()
    dp = Dispatcher(storage=storage)
    
    # Подключаем все роутеры
    dp.include_router(commands_router)
    dp.include_router(tasks_router)
    dp.include_router(callbacks_router)
    
    logger.info("Бот запускается...")
    
    try:
        # Запускаем опрос сервера Telegram
        await dp.start_polling(bot)
    except KeyboardInterrupt:
        logger.info("Бот остановлен по сигналу пользователя")
    except Exception as e:
        logger.error(f"Ошибка при работе бота: {e}")
    finally:
        # Закрываем сессию бота
        await bot.session.close()
        logger.info("Бот завершил работу")

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n✅ Принудительная остановка")