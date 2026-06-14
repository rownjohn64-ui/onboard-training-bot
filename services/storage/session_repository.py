from typing import Dict, Optional
from core.schemas import SessionState, UserState


class SessionRepository:
    """Хранилище сессий пользователей в памяти"""

    def __init__(self):
        self._sessions: Dict[int, SessionState] = {}

    def get(self, user_id: int) -> SessionState:
        """Получить сессию пользователя, создать если нет"""
        if user_id not in self._sessions:
            self._sessions[user_id] = SessionState(user_id=user_id)
        return self._sessions[user_id]

    def save(self, user_id: int, state: SessionState) -> None:
        """Сохранить сессию"""
        self._sessions[user_id] = state

    def delete(self, user_id: int) -> None:
        """Удалить сессию"""
        if user_id in self._sessions:
            del self._sessions[user_id]

    def clear_all(self) -> None:
        """Очистить все сессии"""
        self._sessions.clear()

    def update_state(self, user_id: int, new_state: UserState) -> None:
        """Обновить статус пользователя"""
        if user_id in self._sessions:
            self._sessions[user_id].state = new_state