"""
Модульные тесты для Expense Tracker
Автор: Южаков Алексей Иванович
"""

import unittest
import os
import tempfile
from expense_manager import Expense, ExpenseManager, CATEGORIES

class TestExpense(unittest.TestCase):
    def test_expense_creation(self):
        expense = Expense(500, "🍔 Еда", "2024-06-15", "Обед")
        self.assertEqual(expense.amount, 500)
        self.assertEqual(expense.category, "🍔 Еда")

class TestExpenseManager(unittest.TestCase):
    def setUp(self):
        self.temp_file = tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False)
        self.temp_file.close()
        self.manager = ExpenseManager(self.temp_file.name)
        self.manager.clear_all_expenses()
    
    def tearDown(self):
        if os.path.exists(self.temp_file.name):
            os.unlink(self.temp_file.name)
    
    def test_add_expense_positive(self):
        success, _ = self.manager.add_expense(500, "🍔 Еда", "2024-06-15", "Обед")
        self.assertTrue(success)
    
    def test_add_expense_invalid_amount(self):
        success, _ = self.manager.add_expense(-100, "🍔 Еда", "2024-06-15", "")
        self.assertFalse(success)
    
    def test_filter_by_category(self):
        self.manager.add_expense(500, "🍔 Еда", "2024-06-15", "")
        filtered = self.manager.filter_by_category("🍔 Еда")
        self.assertEqual(len(filtered), 1)
    
    def test_get_total_for_period(self):
        self.manager.add_expense(500, "🍔 Еда", "2024-06-15", "")
        total = self.manager.get_total_for_period("2024-06-15", "2024-06-15")
        self.assertEqual(total, 500)

if __name__ == "__main__":
    unittest.main()