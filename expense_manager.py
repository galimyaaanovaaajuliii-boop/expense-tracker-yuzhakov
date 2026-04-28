"""
Модуль для управления расходами
Содержит логику работы с данными и JSON
Автор: Южаков Алексей Иванович
"""

import json
import os
import re
from datetime import datetime
from typing import List, Dict, Tuple

# Предопределённые категории расходов
CATEGORIES = [
    "🍔 Еда",
    "🚗 Транспорт",
    "🎬 Развлечения",
    "🏠 Жильё",
    "💊 Здоровье",
    "🛍️ Покупки",
    "📚 Образование",
    "💳 Прочее"
]

class Expense:
    """Класс для представления расхода"""
    
    def __init__(self, amount: float, category: str, date: str, description: str = ""):
        self.amount = amount
        self.category = category
        self.date = date
        self.description = description.strip()
        self.created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    def to_dict(self) -> Dict:
        """Преобразует расход в словарь для JSON"""
        return {
            'amount': self.amount,
            'category': self.category,
            'date': self.date,
            'description': self.description,
            'created_at': self.created_at
        }
    
    @classmethod
    def from_dict(cls, data: Dict):
        """Создаёт расход из словаря"""
        expense = cls(
            data['amount'],
            data['category'],
            data['date'],
            data.get('description', '')
        )
        expense.created_at = data.get('created_at', datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        return expense


class ExpenseManager:
    """Класс для управления расходами"""
    
    def __init__(self, filename: str = "expenses.json"):
        self.filename = filename
        self.expenses: List[Expense] = []
        self.load_expenses()
    
    def validate_amount(self, amount: float) -> Tuple[bool, str]:
        """Проверяет корректность суммы"""
        if not isinstance(amount, (int, float)):
            return False, "Сумма должна быть числом!"
        
        if amount <= 0:
            return False, "Сумма должна быть положительным числом!"
        
        if amount > 10000000:
            return False, "Сумма не может превышать 10 000 000 руб.!"
        
        return True, ""
    
    def validate_date(self, date: str) -> Tuple[bool, str]:
        """Проверяет корректность даты"""
        if not date or not date.strip():
            return False, "Дата не может быть пустой!"
        
        date_pattern = r'^\d{4}-\d{2}-\d{2}$'
        if not re.match(date_pattern, date):
            return False, "Неверный формат даты! Используйте ГГГГ-ММ-ДД"
        
        try:
            year, month, day = map(int, date.split('-'))
            datetime(year, month, day)
            return True, ""
        except ValueError:
            return False, "Неверная дата! Проверьте год, месяц и день."
    
    def add_expense(self, amount: float, category: str, date: str, description: str = "") -> Tuple[bool, str]:
        """Добавляет новый расход с валидацией"""
        # Валидация суммы
        is_valid, error_msg = self.validate_amount(amount)
        if not is_valid:
            return False, error_msg
        
        # Валидация даты
        is_valid, error_msg = self.validate_date(date)
        if not is_valid:
            return False, error_msg
        
        # Валидация категории
        if not category or category not in CATEGORIES:
            return False, "Выберите корректную категорию!"
        
        # Создание и добавление расхода
        expense = Expense(amount, category, date, description)
        self.expenses.append(expense)
        self.expenses.sort(key=lambda x: x.date, reverse=True)
        
        if not self.save_expenses():
            return False, "Ошибка при сохранении данных!"
        
        return True, "Расход успешно добавлен!"
    
    def remove_expense(self, index: int) -> Tuple[bool, str]:
        """Удаляет расход по индексу"""
        if 0 <= index < len(self.expenses):
            deleted = self.expenses[index]
            del self.expenses[index]
            self.save_expenses()
            return True, f"Расход на {deleted.amount:,.2f} руб. удалён!"
        return False, "Запись не найдена!"
    
    def get_expenses(self) -> List[Expense]:
        """Возвращает список всех расходов"""
        return self.expenses.copy()
    
    def filter_by_category(self, category: str) -> List[Expense]:
        """Фильтрует расходы по категории"""
        if not category or category == "Все категории":
            return self.get_expenses()
        return [expense for expense in self.expenses if expense.category == category]
    
    def filter_by_date_range(self, start_date: str, end_date: str) -> List[Expense]:
        """Фильтрует расходы по диапазону дат"""
        if not start_date and not end_date:
            return self.get_expenses()
        
        filtered = self.expenses
        
        if start_date:
            filtered = [e for e in filtered if e.date >= start_date]
        
        if end_date:
            filtered = [e for e in filtered if e.date <= end_date]
        
        return filtered
    
    def get_total_for_period(self, start_date: str, end_date: str) -> float:
        """Подсчитывает сумму расходов за период"""
        filtered = self.filter_by_date_range(start_date, end_date)
        return sum(expense.amount for expense in filtered)
    
    def get_statistics(self) -> Dict:
        """Возвращает статистику по расходам"""
        if not self.expenses:
            return {
                'total': 0,
                'avg': 0,
                'max': 0,
                'min': 0,
                'count': 0,
                'by_category': {}
            }
        
        amounts = [e.amount for e in self.expenses]
        by_category = {}
        for expense in self.expenses:
            if expense.category not in by_category:
                by_category[expense.category] = 0
            by_category[expense.category] += expense.amount
        
        return {
            'total': sum(amounts),
            'avg': round(sum(amounts) / len(amounts), 2),
            'max': max(amounts),
            'min': min(amounts),
            'count': len(self.expenses),
            'by_category': by_category
        }
    
    def save_expenses(self) -> bool:
        """Сохраняет расходы в JSON файл"""
        try:
            data = [expense.to_dict() for expense in self.expenses]
            with open(self.filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"Ошибка при сохранении: {e}")
            return False
    
    def load_expenses(self):
        """Загружает расходы из JSON файла"""
        if not os.path.exists(self.filename):
            self.expenses = []
            self.add_example_data()
            return
        
        try:
            with open(self.filename, 'r', encoding='utf-8') as f:
                data = json.load(f)
            self.expenses = [Expense.from_dict(item) for item in data]
            self.expenses.sort(key=lambda x: x.date, reverse=True)
        except Exception as e:
            print(f"Ошибка при загрузке: {e}")
            self.expenses = []
            self.add_example_data()
    
    def add_example_data(self):
        """Добавляет примеры расходов для демонстрации"""
        example_expenses = [
            (500, "🍔 Еда", "2024-06-01", "Обед в кафе"),
            (200, "🚗 Транспорт", "2024-06-01", "Такси"),
            (1500, "🛍️ Покупки", "2024-06-02", "Продукты"),
            (800, "🎬 Развлечения", "2024-06-03", "Кино"),
            (300, "🚗 Транспорт", "2024-06-04", "Метро"),
            (1200, "🍔 Еда", "2024-06-05", "Ужин в ресторане"),
            (5000, "🏠 Жильё", "2024-06-01", "Квартплата"),
            (1000, "💊 Здоровье", "2024-06-07", "Аптека"),
            (700, "🍔 Еда", "2024-06-08", "Продукты"),
            (400, "🚗 Транспорт", "2024-06-09", "Бензин"),
        ]
        for amount, category, date, desc in example_expenses:
            self.add_expense(amount, category, date, desc)
    
    def clear_all_expenses(self):
        """Очищает все расходы (для тестирования)"""
        self.expenses = []
        self.save_expenses()
    
    def get_expenses_count(self) -> int:
        """Возвращает количество расходов"""
        return len(self.expenses)