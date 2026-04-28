"""
Expense Tracker - приложение для отслеживания личных расходов
Автор: Южаков Алексей Иванович
Версия: 1.0
"""

import tkinter as tk
from gui import ExpenseTrackerGUI

def main():
    """Запуск приложения"""
    try:
        root = tk.Tk()
        app = ExpenseTrackerGUI(root)
        root.mainloop()
    except Exception as e:
        print(f"Ошибка при запуске приложения: {e}")

if __name__ == "__main__":
    main()