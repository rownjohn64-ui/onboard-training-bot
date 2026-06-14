import json
from openai import OpenAI
from core.config import config
from core.logging import logger
from .prompts import (
    TRAINING_SYSTEM_PROMPT, QUIZ_GENERATOR_PROMPT,
    QUIZ_CHECKER_PROMPT, FINAL_SUMMARY_PROMPT
)


class AIAssistant:
    def __init__(self):
        self.client = OpenAI(
            api_key=config.OPENAI_API_KEY,
            base_url=config.OPENAI_BASE_URL
        )
        self.model = config.OPENAI_MODEL

    def get_training_response(self, user_message: str, topic: str, material: str, history: list) -> str:
        """Получение ответа от AI-наставника во время обучения"""
        system_prompt = TRAINING_SYSTEM_PROMPT.format(topic=topic, material=material)
        messages = [{"role": "system", "content": system_prompt}]

        # Добавляем историю диалога (не больше 20 сообщений)
        if history:
            messages.extend(history[-20:])

        messages.append({"role": "user", "content": user_message})

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.7
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"Ошибка при получении ответа от AI: {e}")
            return "Извините, произошла ошибка. Пожалуйста, попробуйте ещё раз."

    async def generate_quiz(self, topic: str, material: str, count: int) -> list:
        """Генерация вопросов для теста"""
        prompt = QUIZ_GENERATOR_PROMPT.format(topic=topic, material=material, count=count)

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                response_format={"type": "json_object"},
                temperature=0.5
            )
            data = json.loads(response.choices[0].message.content)
            questions = data.get("questions", [])

            # Убедимся, что сгенерировано нужное количество вопросов
            if len(questions) > count:
                questions = questions[:count]

            return questions
        except Exception as e:
            logger.error(f"Ошибка при генерации теста: {e}")
            # Возвращаем вопросы по умолчанию
            return [
                {"question": "Где должны фиксироваться задачи?", "correct_answer": "В трекере"},
                {"question": "За сколько минут нужно эскалировать блокер?", "correct_answer": "30"},
                {"question": "Что обязательно перед релизом?",
                 "correct_answer": "Code review, зеленые тесты и запись в changelog"}
            ][:count]

    async def check_answer(self, question: str, correct_answer: str, user_answer: str) -> tuple:
        """Проверка ответа пользователя"""
        prompt = QUIZ_CHECKER_PROMPT.format(
            question=question, correct_answer=correct_answer, user_answer=user_answer
        )

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                response_format={"type": "json_object"},
                temperature=0.3
            )
            data = json.loads(response.choices[0].message.content)
            return data.get("is_correct", False), data.get("feedback", "")
        except Exception as e:
            logger.error(f"Ошибка при проверке ответа: {e}")
            return False, "Ошибка проверки. Переходим к следующему вопросу."

    async def generate_summary(self, name: str, topic: str, correct: int, total: int) -> str:
        """Генерация итогового сообщения"""
        percent = round(correct / total * 100, 1)
        prompt = FINAL_SUMMARY_PROMPT.format(
            name=name, topic=topic, correct=correct, total=total, percent=percent
        )

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"Ошибка при генерации итога: {e}")
            return f"Вы ответили правильно на {correct} из {total} вопросов."