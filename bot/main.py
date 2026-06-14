import asyncio

from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    filters,
    ApplicationHandlerStop,
)

from core.config import config
from core.logging import logger
from core.schemas import UserState

from bot.handlers.start import start_command, handle_name
from bot.handlers.training import handle_training_message
from bot.handlers.quiz import handle_quiz_answer

from services.database.database import init_db
from services.storage.session_store import session_repo





async def route_text(update, context):
    """Единый маршрутизатор текстовых сообщений"""

    user_id = update.effective_user.id
    text = update.message.text

    state = session_repo.get(user_id)

    logger.info(
        f"ROUTE_TEXT | user={user_id} | state={state.state} | text={text}"
    )

    if state.state == UserState.AWAITING_NAME:
        await handle_name(update, context)
        raise ApplicationHandlerStop

    if state.state == UserState.TRAINING:
        await handle_training_message(update, context)
        raise ApplicationHandlerStop

    if state.state == UserState.QUIZ:
        await handle_quiz_answer(update, context)
        raise ApplicationHandlerStop

    await update.message.reply_text(
        "Напишите /start, чтобы начать обучение."
    )
    raise ApplicationHandlerStop


async def main():
    logger.info("🚀 Запуск бота для обучения сотрудников...")

    try:
        await init_db()
        logger.info("✅ База данных инициализирована")
    except Exception as e:
        logger.warning(
            f"⚠️ Не удалось инициализировать БД "
            f"(возможно, PostgreSQL не запущен): {e}"
        )

    app = Application.builder().token(config.BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, route_text))

    logger.info("✅ Бот запущен. Ожидание сообщений...")

    await app.initialize()
    await app.start()
    await app.updater.start_polling()

    try:
        while True:
            await asyncio.sleep(1)
    except KeyboardInterrupt:
        logger.info("🛑 Бот остановлен")
    finally:
        await app.updater.stop()
        await app.stop()
        await app.shutdown()


if __name__ == "__main__":
    asyncio.run(main())