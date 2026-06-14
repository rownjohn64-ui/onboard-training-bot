from pydantic import BaseModel
from typing import Optional, List
from enum import Enum

class UserState(str, Enum):
    AWAITING_NAME = "awaiting_name"
    TRAINING = "training"
    QUIZ = "quiz"
    COMPLETED = "completed"

class SessionState(BaseModel):
    user_id: int
    name: Optional[str] = None
    state: UserState = UserState.AWAITING_NAME
    questions: List[dict] = []
    current_question_index: int = 0
    answers: List[dict] = []
    total_questions: int = 0
    history: List[dict] = []

class TrainingResult(BaseModel):
    employee_name: str
    telegram_user_id: int
    telegram_chat_id: int
    topic: str
    total_questions: int
    correct_answers: int
    score_percent: float
    final_summary: str