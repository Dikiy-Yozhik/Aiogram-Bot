from typing import Dict

# Хранилище состояний пользователей
_user_states: Dict[int, str] = {}

class StateService:
    """Сервис для управления состояниями пользователей"""
    
    @staticmethod
    def set_user_state(user_id: int, state: str):
        """Установить состояние пользователя"""
        _user_states[user_id] = state
    
    @staticmethod
    def get_user_state(user_id: int) -> str:
        """Получить состояние пользователя"""
        return _user_states.get(user_id, "")
    
    @staticmethod
    def clear_user_state(user_id: int):
        """Очистить состояние пользователя"""
        if user_id in _user_states:
            del _user_states[user_id]
    
    @staticmethod
    def is_user_in_state(user_id: int, state: str) -> bool:
        """Проверить находится ли пользователь в определенном состоянии"""
        return _user_states.get(user_id) == state