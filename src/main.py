import asyncio
from pathlib import Path
import logging
import json

from handlers import admin, service, callback, app, excepts
from middles import userbot

from aiogram import Bot, Dispatcher
from aiogram.filters import Command
from telethon import TelegramClient
import colorlog

# CONSTANTS
CONFIG = json.load(open(Path.cwd().joinpath('src/config.json')))

# LOGGING SETUP
logger = logging.getLogger()
logger.setLevel(logging.DEBUG)
formatter = colorlog.ColoredFormatter(
    '%(log_color)s%(asctime)s - %(name)s - %(message)s'
)

console = logging.StreamHandler()
console.setLevel(logging.INFO)
console.setFormatter(formatter)

debug_file = logging.FileHandler(Path.cwd().joinpath(CONFIG['LOG']['DEBUG']))
debug_file.setLevel(logging.DEBUG)
debug_file.setFormatter(formatter)

info_file = logging.FileHandler(Path.cwd().joinpath(CONFIG['LOG']['INFO']))
info_file.setLevel(logging.INFO)
info_file.setFormatter(formatter)

err_file = logging.FileHandler(Path.cwd().joinpath(CONFIG['LOG']['ERR']))
err_file.setLevel(logging.WARNING)
err_file.setFormatter(formatter)

for handler in [console, debug_file, info_file, err_file]:
    logger.addHandler(handler)

# OBJECT INSTANTIATION
bot = Bot(token=CONFIG['AIOGRAM']['TOKEN'])
dp = Dispatcher(bot=bot)
client = TelegramClient(
    session=str(Path.cwd().joinpath(CONFIG['TELETHON']['SESSION'])),
    api_id=CONFIG['TELETHON']['API_ID'],
    api_hash=CONFIG['TELETHON']['API_HASH']
)
client.start()

# MIDDLEWARE
middle = userbot.UserBot(client=client)
middle.add_func(app.username_reply)

# HANDLERS
dp.message.register(
    admin.stats,
    Command(commands=["stats"]),
    lambda message: message.from_user.id in CONFIG['ADMINS']
)
dp.message.register(service.start, Command(commands=['start']))
dp.message.register(service.lang, Command(commands=['lang']))
dp.message.register(service.help, Command(commands=['help']))
dp.message.register(service.credits, Command(commands=['credits']))
dp.message.register(
    middle.username_reply,
    lambda m: any(x.type == 'mention' for x in (m.entities or []))
)
dp.message.register(app.reply_with_age)

dp.callback_query.register(callback.button_lang)
dp.inline_query.register(callback.query_with_age)
dp.update.outer_middleware(excepts.ErrorLoggingMiddleware())


async def main():
    await dp.start_polling(bot, skip_updates=True)


if __name__ == '__main__':
    asyncio.run(main())
