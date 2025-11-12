from dataclasses import dataclass
from typing import List, Dict
import time

@dataclass
class Task:
    """Модель задачи"""
    id: int
    text: str
    done: bool = False
    created_at: float = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = time.time()
    
    def toggle(self):
        """Переключить статус выполнения"""
        self.done = not self.done
    
    def to_dict(self):
        """Преобразовать в словарь для хранения"""
        return {
            'id': self.id,
            'text': self.text,
            'done': self.done,
            'created_at': self.created_at
        }
    
    @classmethod
    def from_dict(cls, data: Dict):
        """Создать задачу из словаря"""
        return cls(
            id=data['id'],
            text=data['text'],
            done=data['done'],
            created_at=data.get('created_at', time.time())
        )
    