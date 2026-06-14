from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from .models import TrainingResult
from core.schemas import TrainingResult as TrainingResultSchema
from core.logging import logger


class TrainingResultRepository:
    """Репозиторий для работы с результатами обучения"""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def save(self, result: TrainingResultSchema) -> TrainingResult:
        """Сохранить результат в БД"""
        db_result = TrainingResult(
            employee_name=result.employee_name,
            telegram_user_id=result.telegram_user_id,
            telegram_chat_id=result.telegram_chat_id,
            topic=result.topic,
            total_questions=result.total_questions,
            correct_answers=result.correct_answers,
            score_percent=result.score_percent,
            final_summary=result.final_summary
        )
        self.session.add(db_result)
        await self.session.commit()
        await self.session.refresh(db_result)
        logger.info(f"Результат сохранен: {db_result.employee_name} - {db_result.score_percent}%")
        return db_result

    async def get_by_user(self, telegram_user_id: int, limit: int = 10):
        """Получить последние результаты пользователя"""
        stmt = select(TrainingResult).where(
            TrainingResult.telegram_user_id == telegram_user_id
        ).order_by(TrainingResult.created_at.desc()).limit(limit)
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def get_by_name(self, employee_name: str, limit: int = 10):
        """Получить результаты по имени сотрудника"""
        stmt = select(TrainingResult).where(
            TrainingResult.employee_name.ilike(f"%{employee_name}%")
        ).order_by(TrainingResult.created_at.desc()).limit(limit)
        result = await self.session.execute(stmt)
        return result.scalars().all()