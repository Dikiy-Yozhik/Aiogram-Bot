from typing import List, Optional, Dict
from models.task import Task

# Временное хранилище (позже заменим на БД)
_user_tasks: Dict[int, List[Task]] = {}

class TaskService:
    """Сервис для работы с задачами"""
    
    @staticmethod
    def _get_user_tasks(user_id: int) -> List[Task]:
        """Получить задачи пользователя"""
        if user_id not in _user_tasks:
            _user_tasks[user_id] = []
        return _user_tasks[user_id]
    
    @staticmethod
    def add_task(user_id: int, text: str) -> Task:
        """Добавить новую задачу"""
        tasks = TaskService._get_user_tasks(user_id)
        
        # Генерируем ID (максимальный ID + 1)
        task_id = max([task.id for task in tasks], default=0) + 1
        
        # Создаем задачу
        task = Task(id=task_id, text=text)
        tasks.append(task)
        
        return task
    
    @staticmethod
    def get_tasks(user_id: int) -> List[Task]:
        """Получить все задачи пользователя"""
        return TaskService._get_user_tasks(user_id)
    
    @staticmethod
    def get_task(user_id: int, task_id: int) -> Optional[Task]:
        """Найти задачу по ID"""
        tasks = TaskService._get_user_tasks(user_id)
        for task in tasks:
            if task.id == task_id:
                return task
        return None
    
    @staticmethod
    def delete_task(user_id: int, task_id: int) -> bool:
        """Удалить задачу"""
        tasks = TaskService._get_user_tasks(user_id)
        
        for i, task in enumerate(tasks):
            if task.id == task_id:
                tasks.pop(i)
                return True
        
        return False
    
    @staticmethod
    def toggle_task(user_id: int, task_id: int) -> Optional[Task]:
        """Переключить статус выполнения задачи"""
        task = TaskService.get_task(user_id, task_id)
        if task:
            task.toggle()
            return task
        return None
    
    @staticmethod
    def get_task_count(user_id: int) -> int:
        """Получить количество задач пользователя"""
        return len(TaskService._get_user_tasks(user_id))
    
    @staticmethod
    def get_completed_count(user_id: int) -> int:
        """Получить количество выполненных задач"""
        tasks = TaskService._get_user_tasks(user_id)
        return sum(1 for task in tasks if task.done)