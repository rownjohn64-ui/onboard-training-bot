from telegram import Update
from telegram.ext import ContextTypes
from core.logging import logger
from services.storage.session_store import session_repo
from core.schemas import UserState




async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик команды /start"""
    user_id = update.effective_user.id
    username = update.effective_user.username

    # Очищаем старую сессию
    session_repo.delete(user_id)

    # Создаем новую сессию
    state = session_repo.get(user_id)
    state.state = UserState.AWAITING_NAME
    session_repo.save(user_id, state)

    logger.info(f"Пользователь {username} ({user_id}) начал обучение")

    await update.message.reply_text(
        "👋 *Добро пожаловать в систему обучения!*\n\n"
        "Я проведу вас по курсу обучения сотрудников.\n\n"
        "📚 *Тема обучения:* Регламент работы команды\n\n"
        "Пожалуйста, напишите ваше *имя и фамилию*.",
        parse_mode="Markdown"
    )


async def handle_name(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик ввода имени"""
    print("HANDLE_NAME:", update.message.text)
    user_id = update.effective_user.id
    user_message = update.message.text.strip()
    state = session_repo.get(user_id)

    # Проверяем, что мы в нужном состоянии
    if state.state != UserState.AWAITING_NAME:
        return

    from bot.utils.helpers import validate_name

    if not validate_name(user_message):
        await update.message.reply_text(
            "❌ Пожалуйста, введите корректное имя (не пустое, не длиннее 100 символов)."
        )
        return

    state.name = user_message
    state.state = UserState.TRAINING
    session_repo.save(user_id, state)

    session_repo.save(user_id, state)

    logger.info(f"Пользователь {user_id} представился: {state.name}")

    from core.config import config

    await update.message.reply_text(
        f"🎓 *Приятно познакомиться, {state.name}!*\n\n"
        "Начинаем обучение.\n\n"
        f"📖 *Тема:* {config.TRAINING_TOPIC}\n\n"
        f"📄 *Материал для изучения:*\n\n"
        f"_{config.training_material}_\n\n"
        "Вы можете задавать вопросы по материалу.\n"
        "Когда будете готовы к тесту, напишите *готов* или *да*.",
        parse_mode="Markdown"
    )