from telegram import Update
from telegram.ext import ContextTypes

from core.logging import logger
from services.storage.session_store import session_repo
from services.assistant.trainer import AIAssistant
from core.config import config
from core.schemas import UserState
from bot.utils.helpers import extract_ready_for_quiz



assistant = AIAssistant()


READY_PHRASES = [
    "готов",
    "готова",
    "готов к тесту",
    "готова к тесту",
    "да",
    "начинай тест",
    "начать тест",
    "хочу тест",
    "перейти к тесту",
    "тест",
]


async def handle_training_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик сообщений во время обучения"""

    print("HANDLE_NAME:", update.message.text)
    user_id = update.effective_user.id
    user_message = update.message.text or ""
    normalized_message = user_message.strip().lower()

    state = session_repo.get(user_id)
    logger.info(
        f"TRAINING CHECK | user={user_id} | state={state.state} | msg={user_message}"
    )

    logger.info(
        f"TRAINING_HANDLER | user_id={user_id} | "
        f"message='{normalized_message}' | state={state.state}"
    )

    # Если пользователь явно просит тест — пробуем запустить тест
    if normalized_message in READY_PHRASES:
        if state.state != UserState.TRAINING:
            logger.warning(
                f"Пользователь {user_id} написал готовность к тесту, "
                f"но его состояние: {state.state}. Принудительно перевожу в TRAINING."
            )
            state.state = UserState.TRAINING
            session_repo.save(user_id, state)

        await start_quiz(update, user_id, state)
        return

    # Проверяем, что пользователь находится в режиме обучения
    if state.state != UserState.TRAINING:
        logger.warning(
            f"Сообщение от пользователя {user_id} проигнорировано. "
            f"Текущее состояние: {state.state}"
        )
        return

    # Получение ответа от AI
    try:
        response = assistant.get_training_response(
            user_message,
            config.TRAINING_TOPIC,
            config.training_material,
            state.history
        )

        state.history.append({"role": "user", "content": user_message})
        state.history.append({"role": "assistant", "content": response})

        session_repo.save(user_id, state)

        # Проверяем, не предлагает ли AI перейти к тесту
        if extract_ready_for_quiz(response):
            await start_quiz(update, user_id, state)
            return

        await update.message.reply_text(response)

    except Exception as e:
        logger.error(f"Ошибка в обучении для пользователя {user_id}: {e}", exc_info=True)
        await update.message.reply_text(
            "❌ Произошла ошибка. Попробуйте ещё раз или напишите: готова"
        )


async def start_quiz(update: Update, user_id: int, state) -> None:
    """Начало тестирования"""

    logger.info(f"Запуск теста для пользователя {user_id}")

    await update.message.reply_text(
        "📝 Генерирую тестовые вопросы...\n\nПодождите несколько секунд."
    )

    try:
        questions = await assistant.generate_quiz(
            config.TRAINING_TOPIC,
            config.training_material,
            config.QUIZ_QUESTION_COUNT
        )

    except Exception as e:
        logger.error(f"Ошибка генерации теста для пользователя {user_id}: {e}", exc_info=True)
        await update.message.reply_text(
            "❌ Не удалось сгенерировать тест из-за ошибки AI. Проверьте API_KEY, BASE_URL и MODEL в .env."
        )
        return

    if not questions:
        logger.error(f"AI вернул пустой список вопросов для пользователя {user_id}")
        await update.message.reply_text(
            "❌ Не удалось сгенерировать тест. Попробуйте написать: готова"
        )
        return

    state.questions = questions
    state.total_questions = len(questions)
    state.current_question_index = 0
    state.answers = []
    state.state = UserState.QUIZ

    session_repo.save(user_id, state)

    first_q = state.questions[0]

    await update.message.reply_text(
        f"📝 Вопрос 1/{state.total_questions}\n\n"
        f"{first_q['question']}\n\n"
        f"✏️ Напишите ваш ответ:"
    )

    logger.info(
        f"Тест начат для пользователя {user_id}. "
        f"Количество вопросов: {state.total_questions}"
    )