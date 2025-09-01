from aiogram import BaseMiddleware
import logging
import pathlib
import json

CONFIG = json.load(open(pathlib.Path.cwd().joinpath('src/config.json')))

class ErrorLoggingMiddleware(BaseMiddleware):
    async def __call__(self, handler, event, data):
        try:
            return await handler(event, data)
        except Exception as e:
            bot = data.get('bot')
            update = event

            # уведомляем администраторов
            for admin in CONFIG['ADMINS']:
                await bot.send_message(admin, f"Error: {e}")

            # логируем ошибку
            logging.critical(f"Error occurred: {e}", exc_info=True)

            # не пробрасываем ошибку дальше
            return True
