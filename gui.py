"""
Графический интерфейс для Expense Tracker
Автор: Южаков Алексей Иванович
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from expense_manager import ExpenseManager, CATEGORIES

class ExpenseTrackerGUI:
    """Основной класс GUI приложения"""
    
    def __init__(self, root):
        self.root = root
        self.expense_manager = ExpenseManager()
        
        # Настройка главного окна
        self.root.title("Expense Tracker - Трекер расходов")
        self.root.geometry("1100x750")
        self.root.configure(bg='#1a1a2e')
        
        # Создание интерфейса
        self.create_widgets()
        
        # Загрузка данных
        self.refresh_expenses_list()
        self.update_category_filter()
        self.update_statistics()
    
    def create_widgets(self):
        """Создание всех виджетов интерфейса"""
        
        main_frame = tk.Frame(self.root, bg='#1a1a2e')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # Заголовок
        title_label = tk.Label(main_frame, text="💰 Трекер личных расходов 💰", 
                               font=('Arial', 20, 'bold'), bg='#1a1a2e', fg='#00d2d3')
        title_label.pack(pady=10)
        
        # Форма добавления
        self.create_input_frame(main_frame)
        
        # Панель фильтрации
        self.create_filter_frame(main_frame)
        
        # Статистика
        self.create_stats_frame(main_frame)
        
        # Таблица расходов
        self.create_expenses_table(main_frame)
        
        # Панель подсчёта суммы за период
        self.create_period_sum_frame(main_frame)
        
        # Статус бар
        self.status_var = tk.StringVar()
        self.status_var.set("✅ Готов к работе")
        status_bar = tk.Label(main_frame, textvariable=self.status_var, 
                              relief=tk.SUNKEN, anchor=tk.W, bg='#16213e', fg='white')
        status_bar.pack(fill=tk.X, pady=(10, 0))
    
    def create_input_frame(self, parent):
        """Создание формы ввода нового расхода"""
        input_frame = tk.LabelFrame(parent, text="➕ Добавить расход", 
                                     font=('Arial', 12, 'bold'), bg='#1a1a2e', fg='white',
                                     bd=2, relief=tk.GROOVE)
        input_frame.pack(fill=tk.X, pady=10)
        
        inner_frame = tk.Frame(input_frame, bg='#1a1a2e')
        inner_frame.pack(padx=15, pady=15)
        
        # Сумма
        tk.Label(inner_frame, text="💰 Сумма (руб):", bg='#1a1a2e', fg='white',
                font=('Arial', 10)).grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        self.amount_entry = tk.Entry(inner_frame, width=15, font=('Arial', 11))
        self.amount_entry.grid(row=0, column=1, padx=5, pady=5)
        
        # Категория
        tk.Label(inner_frame, text="📂 Категория:", bg='#1a1a2e', fg='white',
                font=('Arial', 10)).grid(row=0, column=2, sticky=tk.W, padx=5, pady=5)
        self.category_var = tk.StringVar(value=CATEGORIES[0])
        self.category_combo = ttk.Combobox(inner_frame, textvariable=self.category_var,
                                            values=CATEGORIES, width=15, state='readonly')
        self.category_combo.grid(row=0, column=3, padx=5, pady=5)
        
        # Дата
        tk.Label(inner_frame, text="📅 Дата (ГГГГ-ММ-ДД):", bg='#1a1a2e', fg='white',
                font=('Arial', 10)).grid(row=0, column=4, sticky=tk.W, padx=5, pady=5)
        self.date_entry = tk.Entry(inner_frame, width=12, font=('Arial', 11))
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.date_entry.grid(row=0, column=5, padx=5, pady=5)
        
        # Описание
        tk.Label(inner_frame, text="📝 Описание:", bg='#1a1a2e', fg='white',
                font=('Arial', 10)).grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        self.desc_entry = tk.Entry(inner_frame, width=60, font=('Arial', 11))
        self.desc_entry.grid(row=1, column=1, columnspan=5, padx=5, pady=5, sticky=tk.W)
        
        # Кнопка добавления
        add_btn = tk.Button(inner_frame, text="➕ Добавить расход", 
                           command=self.add_expense, bg='#00d2d3', fg='#1a1a2e',
                           font=('Arial', 11, 'bold'), padx=20, pady=5)
        add_btn.grid(row=2, column=0, columnspan=6, pady=10)
    
    def create_filter_frame(self, parent):
        """Создание панели фильтрации"""
        filter_frame = tk.LabelFrame(parent, text="🔍 Фильтрация", 
                                      font=('Arial', 12, 'bold'), bg='#1a1a2e', fg='white',
                                      bd=2, relief=tk.GROOVE)
        filter_frame.pack(fill=tk.X, pady=10)
        
        inner_frame = tk.Frame(filter_frame, bg='#1a1a2e')
        inner_frame.pack(padx=15, pady=10)
        
        # Фильтр по категории
        tk.Label(inner_frame, text="Категория:", bg='#1a1a2e', fg='white').grid(row=0, column=0, padx=5)
        self.category_filter_var = tk.StringVar(value="Все категории")
        self.category_filter_combo = ttk.Combobox(inner_frame, textvariable=self.category_filter_var,
                                                   values=["Все категории"] + CATEGORIES, 
                                                   width=15, state='readonly')
        self.category_filter_combo.grid(row=0, column=1, padx=5)
        self.category_filter_combo.bind('<<ComboboxSelected>>', lambda e: self.apply_filters())
        
        # Фильтр по дате
        tk.Label(inner_frame, text="Дата с:", bg='#1a1a2e', fg='white').grid(row=0, column=2, padx=5)
        self.start_date_var = tk.StringVar(value="")
        self.start_date_entry = tk.Entry(inner_frame, textvariable=self.start_date_var, width=12)
        self.start_date_entry.grid(row=0, column=3, padx=5)
        
        tk.Label(inner_frame, text="по:", bg='#1a1a2e', fg='white').grid(row=0, column=4, padx=5)
        self.end_date_var = tk.StringVar(value="")
        self.end_date_entry = tk.Entry(inner_frame, textvariable=self.end_date_var, width=12)
        self.end_date_entry.grid(row=0, column=5, padx=5)
        
        # Кнопки
        btn_frame = tk.Frame(inner_frame, bg='#1a1a2e')
        btn_frame.grid(row=1, column=0, columnspan=6, pady=10)
        
        apply_btn = tk.Button(btn_frame, text="🔍 Применить фильтры", 
                             command=self.apply_filters, bg='#0abde3', fg='white', padx=15)
        apply_btn.pack(side=tk.LEFT, padx=5)
        
        reset_btn = tk.Button(btn_frame, text="🔄 Сбросить фильтры", 
                             command=self.reset_filters, bg='#e17055', fg='white', padx=15)
        reset_btn.pack(side=tk.LEFT, padx=5)
    
    def create_stats_frame(self, parent):
        """Создание панели статистики"""
        self.stats_frame = tk.LabelFrame(parent, text="📊 Общая статистика", 
                                          font=('Arial', 12, 'bold'), bg='#1a1a2e', fg='white',
                                          bd=2, relief=tk.GROOVE)
        self.stats_frame.pack(fill=tk.X, pady=10)
        
        self.stats_label = tk.Label(self.stats_frame, text="", 
                                     font=('Arial', 10), bg='#1a1a2e', fg='#00d2d3')
        self.stats_label.pack(padx=15, pady=10)
    
    def create_expenses_table(self, parent):
        """Создание таблицы расходов"""
        table_frame = tk.LabelFrame(parent, text="📋 Список расходов", 
                                     font=('Arial', 12, 'bold'), bg='#1a1a2e', fg='white',
                                     bd=2, relief=tk.GROOVE)
        table_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        container = tk.Frame(table_frame, bg='#1a1a2e')
        container.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        columns = ('date', 'category', 'amount', 'description', 'created_at')
        self.tree = ttk.Treeview(container, columns=columns, show='headings', height=10)
        
        self.tree.heading('date', text='📅 Дата')
        self.tree.heading('category', text='📂 Категория')
        self.tree.heading('amount', text='💰 Сумма (руб)')
        self.tree.heading('description', text='📝 Описание')
        self.tree.heading('created_at', text='🕐 Добавлено')
        
        self.tree.column('date', width=100, anchor=tk.CENTER)
        self.tree.column('category', width=120, anchor=tk.CENTER)
        self.tree.column('amount', width=100, anchor=tk.CENTER)
        self.tree.column('description', width=350)
        self.tree.column('created_at', width=140, anchor=tk.CENTER)
        
        scrollbar = ttk.Scrollbar(container, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        delete_btn = tk.Button(table_frame, text="🗑️ Удалить выбранный расход", 
                               command=self.delete_expense, bg='#ee5a24', fg='white',
                               font=('Arial', 10), padx=15, pady=3)
        delete_btn.pack(pady=5)
    
    def create_period_sum_frame(self, parent):
        """Создание панели подсчёта суммы за период"""
        period_frame = tk.LabelFrame(parent, text="💰 Подсчёт суммы за период", 
                                      font=('Arial', 12, 'bold'), bg='#1a1a2e', fg='white',
                                      bd=2, relief=tk.GROOVE)
        period_frame.pack(fill=tk.X, pady=10)
        
        inner_frame = tk.Frame(period_frame, bg='#1a1a2e')
        inner_frame.pack(padx=15, pady=10)
        
        tk.Label(inner_frame, text="Дата с:", bg='#1a1a2e', fg='white').grid(row=0, column=0, padx=5)
        self.period_start_var = tk.StringVar(value="")
        self.period_start_entry = tk.Entry(inner_frame, textvariable=self.period_start_var, width=12)
        self.period_start_entry.grid(row=0, column=1, padx=5)
        
        tk.Label(inner_frame, text="по:", bg='#1a1a2e', fg='white').grid(row=0, column=2, padx=5)
        self.period_end_var = tk.StringVar(value="")
        self.period_end_entry = tk.Entry(inner_frame, textvariable=self.period_end_var, width=12)
        self.period_end_entry.grid(row=0, column=3, padx=5)
        
        calc_btn = tk.Button(inner_frame, text="🧮 Подсчитать сумму", 
                            command=self.calculate_period_sum, bg='#feca57', fg='#1a1a2e',
                            font=('Arial', 10, 'bold'), padx=15)
        calc_btn.grid(row=0, column=4, padx=10)
        
        self.period_sum_var = tk.StringVar(value="")
        period_sum_label = tk.Label(inner_frame, textvariable=self.period_sum_var, 
                                     bg='#1a1a2e', fg='#00d2d3', font=('Arial', 14, 'bold'))
        period_sum_label.grid(row=1, column=0, columnspan=5, pady=10)
    
    def add_expense(self):
        """Добавляет новый расход"""
        amount_str = self.amount_entry.get()
        category = self.category_var.get()
        date = self.date_entry.get()
        description = self.desc_entry.get()
        
        if not amount_str:
            messagebox.showerror("Ошибка", "Введите сумму расхода!")
            return
        
        try:
            amount = float(amount_str)
        except ValueError:
            messagebox.showerror("Ошибка", "Сумма должна быть числом!")
            return
        
        success, message = self.expense_manager.add_expense(amount, category, date, description)
        
        if success:
            messagebox.showinfo("Успех", message)
            self.clear_input_fields()
            self.refresh_expenses_list()
            self.update_category_filter()
            self.update_statistics()
            self.status_var.set(f"✅ Добавлен расход на {amount:,.2f} руб.")
        else:
            messagebox.showerror("Ошибка", message)
    
    def clear_input_fields(self):
        """Очищает поля ввода"""
        self.amount_entry.delete(0, tk.END)
        self.desc_entry.delete(0, tk.END)
        self.date_entry.delete(0, tk.END)
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.category_var.set(CATEGORIES[0])
    
    def refresh_expenses_list(self):
        """Обновляет список расходов с учётом фильтров"""
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        expenses = self.expense_manager.get_expenses()
        expenses = self.apply_filters_to_expenses(expenses)
        
        for expense in expenses:
            self.tree.insert('', tk.END, values=(
                expense.date,
                expense.category,
                f"{expense.amount:,.2f}",
                expense.description if expense.description else "—",
                expense.created_at
            ))
        
        self.status_var.set(f"📋 Расходов: {len(expenses)}")
    
    def apply_filters_to_expenses(self, expenses):
        """Применяет фильтры к расходам"""
        filtered = expenses.copy()
        
        selected_category = self.category_filter_var.get()
        if selected_category != "Все категории":
            filtered = [e for e in filtered if e.category == selected_category]
        
        start_date = self.start_date_var.get()
        end_date = self.end_date_var.get()
        
        if start_date:
            filtered = [e for e in filtered if e.date >= start_date]
        if end_date:
            filtered = [e for e in filtered if e.date <= end_date]
        
        return filtered
    
    def apply_filters(self):
        """Применяет фильтры"""
        self.refresh_expenses_list()
        self.status_var.set("🔍 Фильтры применены")
    
    def reset_filters(self):
        """Сбрасывает фильтры"""
        self.category_filter_var.set("Все категории")
        self.start_date_var.set("")
        self.end_date_var.set("")
        self.refresh_expenses_list()
        self.status_var.set("🔄 Фильтры сброшены")
    
    def calculate_period_sum(self):
        """Подсчитывает сумму расходов за период"""
        start_date = self.period_start_var.get()
        end_date = self.period_end_var.get()
        
        if start_date:
            is_valid, msg = self.expense_manager.validate_date(start_date)
            if not is_valid:
                messagebox.showerror("Ошибка", f"Дата начала: {msg}")
                return
        
        if end_date:
            is_valid, msg = self.expense_manager.validate_date(end_date)
            if not is_valid:
                messagebox.showerror("Ошибка", f"Дата окончания: {msg}")
                return
        
        total = self.expense_manager.get_total_for_period(start_date, end_date)
        
        period_text = ""
        if start_date and end_date:
            period_text = f"с {start_date} по {end_date}"
        elif start_date:
            period_text = f"с {start_date} по настоящее время"
        elif end_date:
            period_text = f"с начала по {end_date}"
        else:
            period_text = "за всё время"
        
        self.period_sum_var.set(f"📊 Сумма расходов {period_text}: {total:,.2f} руб.")
        self.status_var.set(f"💰 Подсчитана сумма: {total:,.2f} руб.")
    
    def update_category_filter(self):
        """Обновляет список категорий в фильтре"""
        self.category_filter_combo['values'] = ["Все категории"] + CATEGORIES
    
    def update_statistics(self):
        """Обновляет статистику"""
        stats = self.expense_manager.get_statistics()
        
        if stats['count'] == 0:
            stats_text = "📭 Нет расходов. Добавьте первый расход!"
        else:
            stats_text = (f"💰 Всего: {stats['total']:,.2f} руб. | "
                         f"📊 Средний: {stats['avg']:,.2f} руб. | "
                         f"📈 Макс: {stats['max']:,.2f} руб. | "
                         f"📉 Мин: {stats['min']:,.2f} руб. | "
                         f"📋 Количество: {stats['count']}")
        
        self.stats_label.config(text=stats_text)
    
    def delete_expense(self):
        """Удаляет выбранный расход"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Предупреждение", "Выберите расход для удаления!")
            return
        
        item = self.tree.item(selected[0])
        expense_amount = item['values'][2].replace(',', '')
        
        if messagebox.askyesno("Подтверждение", f"Удалить расход на {expense_amount} руб.?"):
            for i, expense in enumerate(self.expense_manager.get_expenses()):
                if expense.amount == float(expense_amount):
                    success, message = self.expense_manager.remove_expense(i)
                    if success:
                        messagebox.showinfo("Успех", message)
                    else:
                        messagebox.showerror("Ошибка", message)
                    break
            
            self.refresh_expenses_list()
            self.update_category_filter()
            self.update_statistics()
            self.status_var.set("🗑️ Расход удалён")