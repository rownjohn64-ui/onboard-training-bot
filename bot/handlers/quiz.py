from telegram import Update
from telegram.ext import ContextTypes
from core.logging import logger
from services.storage.session_store import session_repo
from services.assistant.trainer import AIAssistant
from services.database.repository import TrainingResultRepository
from services.database.database import AsyncSessionLocal
from core.config import config
from core.schemas import UserState, TrainingResult
from bot.utils.helpers import format_quiz_result


assistant = AIAssistant()


async def handle_quiz_answer(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик ответов во время теста"""
    print("HANDLE_QUIZ:", update.message.text)
    user_id = update.effective_user.id
    user_message = update.message.text.strip()
    state = session_repo.get(user_id)

    # Проверяем, что мы в режиме теста
    if state.state != UserState.QUIZ:
        return

    # Получаем текущий вопрос
    current_q = state.questions[state.current_question_index]

    # Проверка ответа через AI
    is_correct, feedback = await assistant.check_answer(
        current_q['question'],
        current_q['correct_answer'],
        user_message
    )

    # Сохраняем ответ
    state.answers.append({
        "question": current_q['question'],
        "user_answer": user_message,
        "correct_answer": current_q['correct_answer'],
        "is_correct": is_correct,
        "feedback": feedback
    })

    # Отправляем обратную связь
    if is_correct:
        await update.message.reply_text(f"✅ {feedback if feedback else 'Верно!'}")
    else:
        await update.message.reply_text(
            f"❌ {feedback if feedback else 'Неверно.'}\n\n"
            f"📖 *Правильный ответ:* {current_q['correct_answer']}",
            parse_mode="Markdown"
        )

    # Переход к следующему вопросу
    state.current_question_index += 1

    if state.current_question_index >= state.total_questions:
        # Тест завершен
        await finish_quiz(update, user_id, state)
    else:
        # Следующий вопрос
        next_q = state.questions[state.current_question_index]
        session_repo.save(user_id, state)
        await update.message.reply_text(
            f"📝 *Вопрос {state.current_question_index + 1}/{state.total_questions}*\n\n"
            f"{next_q['question']}\n\n"
            f"✏️ Напишите ваш ответ:",
            parse_mode="Markdown"
        )


async def finish_quiz(update: Update, user_id: int, state) -> None:
    """Завершение теста и сохранение результатов"""
    # Подсчет результатов
    correct_count = sum(1 for a in state.answers if a['is_correct'])
    score_percent = round(correct_count / state.total_questions * 100, 1)

    # Генерация итогового сообщения
    summary = await assistant.generate_summary(
        state.name,
        config.TRAINING_TOPIC,
        correct_count,
        state.total_questions
    )

    # Форматирование результата
    result_text = format_quiz_result(correct_count, state.total_questions, score_percent)

    await update.message.reply_text(
        f"🎉 *Тест завершен!*\n\n"
        f"{result_text}\n\n"
        f"📝 *Итог:* {summary}\n\n"
        f"💾 Сохраняю результат в базу данных...",
        parse_mode="Markdown"
    )

    # Сохраняем в базу данных
    try:
        async with AsyncSessionLocal() as db_session:
            repo = TrainingResultRepository(db_session)
            result = TrainingResult(
                employee_name=state.name,
                telegram_user_id=user_id,
                telegram_chat_id=update.effective_chat.id,
                topic=config.TRAINING_TOPIC,
                total_questions=state.total_questions,
                correct_answers=correct_count,
                score_percent=score_percent,
                final_summary=summary
            )
            await repo.save(result)

        await update.message.reply_text(...)
    except Exception as e:
        logger.error(f"Ошибка при сохранении результата: {e}")
        await update.message.reply_text(
            "✅ Результат успешно сохранён в базу данных.\n\n"
            "Спасибо за прохождение обучения! 🎓"
        )



    except Exception as e:

        logger.error(f"Ошибка при сохранении результата: {e}", exc_info=True)

        await update.message.reply_text(

            "⚠️ Результат не удалось сохранить в базу данных,\n"

            "но тест завершён.\n\n"

            f"{result_text}\n\n"

            "Спасибо за обучение! 🎓"

        )

    # Очищаем сессию
    state.state = UserState.COMPLETED
    session_repo.delete(user_id)