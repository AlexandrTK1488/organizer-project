"""
ПЕРСОНАЛЬНЫЙ ОРГАНАЙЗЕР (To-Do List)
Графический интерфейс на Tkinter
Лабораторные работы №1 и №3
"""

import tkinter as tk
from tkinter import ttk, messagebox, font
import json
import os
from datetime import datetime
from tkinter.scrolledtext import ScrolledText

# =============================================================================
# КЛАСС ДЛЯ РАБОТЫ С ДАННЫМИ
# =============================================================================
class DataManager:
    """Сервисный модуль для работы с файлами"""
    FILE_NAME = "tasks.json"

    @staticmethod
    def load_tasks():
        """Загружает задачи из файла"""
        if not os.path.exists(DataManager.FILE_NAME):
            return []
        try:
            with open(DataManager.FILE_NAME, 'r', encoding='utf-8') as file:
                return json.load(file)
        except:
            return []

    @staticmethod
    def save_tasks(tasks):
        """Сохраняет задачи в файл"""
        with open(DataManager.FILE_NAME, 'w', encoding='utf-8') as file:
            json.dump(tasks, file, ensure_ascii=False, indent=4)

# =============================================================================
# ГЛАВНОЕ ОКНО ПРИЛОЖЕНИЯ
# =============================================================================
class OrganizerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Персональный органайзер")
        self.root.geometry("900x600")
        self.root.minsize(800, 500)

        # Центрируем окно на экране
        self.center_window()

        self.tasks = []
        self.load_tasks()

        # Настройка стилей
        self.setup_styles()

        # Создание интерфейса
        self.setup_menu()
        self.setup_ui()

        # Обновляем данные
        self.update_task_list()
        self.update_statistics()

    def center_window(self):
        """Центрирует окно на экране"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')

    def setup_styles(self):
        """Настройка стилей для виджетов"""
        style = ttk.Style()

        # Цветовая схема
        self.colors = {
            'bg': '#f0f0f0',
            'fg': '#333333',
            'accent': '#4CAF50',
            'accent_light': '#81C784',
            'danger': '#f44336',
            'warning': '#ff9800',
            'info': '#2196F3'
        }

        # Настраиваем стили для кнопок
        style.configure('Accent.TButton',
                       background=self.colors['accent'],
                       foreground='white',
                       padding=10)

        style.configure('Task.TFrame', background='white', relief='solid', borderwidth=1)

    def setup_menu(self):
        """Создание главного меню"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        # Меню Файл
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Файл", menu=file_menu)
        file_menu.add_command(label="Сохранить", command=self.save_tasks, accelerator="Ctrl+S")
        file_menu.add_separator()
        file_menu.add_command(label="Выход", command=self.root.quit, accelerator="Ctrl+Q")

        # Меню Помощь
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Помощь", menu=help_menu)
        help_menu.add_command(label="О программе", command=self.show_about)

        # Горячие клавиши
        self.root.bind('<Control-s>', lambda e: self.save_tasks())
        self.root.bind('<Control-q>', lambda e: self.root.quit())

    def setup_ui(self):
        """Создание основного интерфейса"""
        # Главный контейнер
        main_container = ttk.Frame(self.root, padding="10")
        main_container.pack(fill=tk.BOTH, expand=True)

        # Заголовок
        title_frame = ttk.Frame(main_container)
        title_frame.pack(fill=tk.X, pady=(0, 10))

        title_label = tk.Label(
            title_frame,
            text="📋 ПЕРСОНАЛЬНЫЙ ОРГАНАЙЗЕР",
            font=("Arial", 18, "bold"),
            fg=self.colors['accent']
        )
        title_label.pack()

        subtitle_label = tk.Label(
            title_frame,
            text="Управляй своими задачами эффективно",
            font=("Arial", 10),
            fg=self.colors['fg']
        )
        subtitle_label.pack()

        # Блок с вкладками
        self.notebook = ttk.Notebook(main_container)
        self.notebook.pack(fill=tk.BOTH, expand=True, pady=10)

        # Вкладка "Задачи"
        self.tasks_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.tasks_frame, text="📌 Задачи")
        self.setup_tasks_tab()

        # Вкладка "Статистика" (НОВЫЙ МОДУЛЬ для ЛР №3)
        self.stats_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.stats_frame, text="📊 Статистика")
        self.setup_stats_tab()

        # Вкладка "О программе"
        self.about_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.about_frame, text="ℹ️ О программе")
        self.setup_about_tab()

        # Статус бар
        self.create_status_bar(main_container)

    def setup_tasks_tab(self):
        """Настройка вкладки с задачами"""
        # Основной фрейм вкладки
        main_frame = ttk.Frame(self.tasks_frame, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Верхняя панель с поиском
        search_frame = ttk.Frame(main_frame)
        search_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(search_frame, text="🔍 Поиск:").pack(side=tk.LEFT, padx=(0, 5))
        self.search_var = tk.StringVar()
        self.search_var.trace('w', lambda *args: self.filter_tasks())
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var, width=30)
        search_entry.pack(side=tk.LEFT)

        ttk.Button(
            search_frame,
            text="Сбросить",
            command=lambda: [self.search_var.set(""), self.update_task_list()]
        ).pack(side=tk.LEFT, padx=5)

        # Статистика задач
        stats_frame = ttk.Frame(main_frame)
        stats_frame.pack(fill=tk.X, pady=(0, 10))

        self.total_tasks_var = tk.StringVar(value="Всего: 0")
        self.completed_tasks_var = tk.StringVar(value="Выполнено: 0")
        self.pending_tasks_var = tk.StringVar(value="Осталось: 0")

        ttk.Label(stats_frame, textvariable=self.total_tasks_var, font=("Arial", 10, "bold")).pack(side=tk.LEFT, padx=10)
        ttk.Label(stats_frame, textvariable=self.completed_tasks_var, font=("Arial", 10)).pack(side=tk.LEFT, padx=10)
        ttk.Label(stats_frame, textvariable=self.pending_tasks_var, font=("Arial", 10)).pack(side=tk.LEFT, padx=10)

        # Разделитель
        ttk.Separator(main_frame, orient='horizontal').pack(fill=tk.X, pady=5)

        # Контейнер для списка задач и кнопок
        content_frame = ttk.Frame(main_frame)
        content_frame.pack(fill=tk.BOTH, expand=True)

        # Левая часть - список задач
        left_frame = ttk.Frame(content_frame)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Заголовок списка
        list_header = ttk.Frame(left_frame)
        list_header.pack(fill=tk.X)

        ttk.Label(list_header, text="📋 Список задач:", font=("Arial", 11, "bold")).pack(side=tk.LEFT)

        self.sort_var = tk.StringVar(value="date")
        sort_menu = ttk.Combobox(
            list_header,
            textvariable=self.sort_var,
            values=["По дате", "По названию", "По статусу"],
            state="readonly",
            width=15
        )
        sort_menu.pack(side=tk.RIGHT)
        sort_menu.bind('<<ComboboxSelected>>', lambda e: self.update_task_list())

        # Список задач с прокруткой
        list_frame = ttk.Frame(left_frame)
        list_frame.pack(fill=tk.BOTH, expand=True, pady=(5, 0))

        # Создаем Canvas для прокрутки
        canvas = tk.Canvas(list_frame, bg='white', highlightthickness=0)
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=canvas.yview)
        self.scrollable_frame = ttk.Frame(canvas)

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Правая часть - кнопки управления
        right_frame = ttk.Frame(content_frame, padding=(10, 0, 0, 0))
        right_frame.pack(side=tk.RIGHT, fill=tk.Y)

        # Панель с кнопками
        buttons_frame = ttk.LabelFrame(right_frame, text="🔧 Управление", padding=10)
        buttons_frame.pack(fill=tk.Y, expand=True)

        # Кнопки с иконками (текстовые эмодзи вместо иконок)
        buttons = [
            ("➕ Добавить задачу", self.add_task, self.colors['accent']),
            ("✏️ Редактировать", self.edit_task, self.colors['info']),
            ("✅ Выполнено", self.complete_task, self.colors['accent_light']),
            ("🗑️ Удалить", self.delete_task, self.colors['danger'])
        ]

        for text, command, color in buttons:
            btn = tk.Button(
                buttons_frame,
                text=text,
                command=command,
                bg=color,
                fg='white',
                font=("Arial", 10, "bold"),
                padx=20,
                pady=10,
                relief=tk.FLAT,
                cursor="hand2"
            )
            btn.pack(fill=tk.X, pady=5)

            # Эффект при наведении
            btn.bind("<Enter>", lambda e, b=btn, c=color: b.configure(bg=self.lighten_color(c)))
            btn.bind("<Leave>", lambda e, b=btn, c=color: b.configure(bg=c))

        # Кнопка сохранения
        ttk.Separator(buttons_frame, orient='horizontal').pack(fill=tk.X, pady=10)

        save_btn = tk.Button(
            buttons_frame,
            text="💾 Сохранить все",
            command=self.save_tasks,
            bg=self.colors['info'],
            fg='white',
            font=("Arial", 10),
            padx=20,
            pady=8,
            relief=tk.FLAT,
            cursor="hand2"
        )
        save_btn.pack(fill=tk.X)

    def setup_stats_tab(self):
        """Настройка вкладки статистики (НОВЫЙ МОДУЛЬ)"""
        main_frame = ttk.Frame(self.stats_frame, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Заголовок
        title_label = tk.Label(
            main_frame,
            text="📊 СТАТИСТИКА ЗАДАЧ",
            font=("Arial", 16, "bold"),
            fg=self.colors['accent']
        )
        title_label.pack(pady=(0, 20))

        # Верхняя панель с общей статистикой
        stats_panel = ttk.Frame(main_frame)
        stats_panel.pack(fill=tk.X, pady=10)

        # Карточки статистики
        self.create_stat_card(stats_panel, "📌 Всего задач", "0", 0, 0)
        self.create_stat_card(stats_panel, "✅ Выполнено", "0", 0, 1)
        self.create_stat_card(stats_panel, "⭕ Активных", "0", 0, 2)

        # Прогресс бар
        progress_frame = ttk.LabelFrame(main_frame, text="Прогресс выполнения", padding=10)
        progress_frame.pack(fill=tk.X, pady=10)

        self.progress_var = tk.DoubleVar(value=0)
        self.progress_bar = ttk.Progressbar(
            progress_frame,
            variable=self.progress_var,
            maximum=100,
            length=400,
            mode='determinate'
        )
        self.progress_bar.pack(pady=5)

        self.progress_label = ttk.Label(progress_frame, text="0% выполнено")
        self.progress_label.pack()

        # Детальная статистика
        details_frame = ttk.LabelFrame(main_frame, text="Детальная информация", padding=10)
        details_frame.pack(fill=tk.BOTH, expand=True, pady=10)

        # Создаем текстовое поле с прокруткой
        self.stats_text = ScrolledText(
            details_frame,
            height=12,
            font=("Courier", 10),
            wrap=tk.WORD,
            bg='#f8f9fa'
        )
        self.stats_text.pack(fill=tk.BOTH, expand=True)

        # Кнопка обновления
        refresh_btn = tk.Button(
            main_frame,
            text="🔄 Обновить статистику",
            command=self.update_statistics,
            bg=self.colors['info'],
            fg='white',
            font=("Arial", 10),
            padx=20,
            pady=8,
            relief=tk.FLAT,
            cursor="hand2"
        )
        refresh_btn.pack(pady=10)

    def create_stat_card(self, parent, title, value, row, col):
        """Создает карточку для статистики"""
        card = tk.Frame(parent, bg='white', relief=tk.RAISED, bd=1)
        card.grid(row=row, column=col, padx=5, pady=5, sticky='nsew')

        parent.grid_columnconfigure(col, weight=1)

        title_label = tk.Label(
            card,
            text=title,
            font=("Arial", 10),
            bg='white',
            fg=self.colors['fg']
        )
        title_label.pack(pady=(10, 5))

        value_label = tk.Label(
            card,
            text=value,
            font=("Arial", 16, "bold"),
            bg='white',
            fg=self.colors['accent']
        )
        value_label.pack(pady=(0, 10))

        # Сохраняем ссылку на value_label для обновления
        if title == "📌 Всего задач":
            self.stats_total_label = value_label
        elif title == "✅ Выполнено":
            self.stats_completed_label = value_label
        elif title == "⭕ Активных":
            self.stats_active_label = value_label

    def setup_about_tab(self):
        """Настройка вкладки 'О программе'"""
        main_frame = ttk.Frame(self.about_frame, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Логотип (текстовый)
        logo_label = tk.Label(
            main_frame,
            text="📋",
            font=("Arial", 48),
            fg=self.colors['accent']
        )
        logo_label.pack(pady=20)

        # Название
        title_label = tk.Label(
            main_frame,
            text="Персональный органайзер",
            font=("Arial", 18, "bold"),
            fg=self.colors['accent']
        )
        title_label.pack()

        # Версия
        version_label = tk.Label(
            main_frame,
            text="Версия 2.0 (с модулем статистики)",
            font=("Arial", 11),
            fg=self.colors['fg']
        )
        version_label.pack(pady=5)

        # Описание
        description = """
        Программа для управления задачами (To-Do List)
        
        Возможности:
        • Добавление, редактирование и удаление задач
        • Отметка задач как выполненных
        • Поиск и сортировка задач
        • Детальная статистика
        • Автоматическое сохранение
        
        Разработано для лабораторных работ №1 и №3
        по дисциплине "Технология разработки ПО"
        """

        desc_label = tk.Label(
            main_frame,
            text=description,
            font=("Arial", 10),
            fg=self.colors['fg'],
            justify=tk.LEFT
        )
        desc_label.pack(pady=20)

        # Дата и время
        self.time_label = tk.Label(
            main_frame,
            text="",
            font=("Arial", 9),
            fg='gray'
        )
        self.time_label.pack(side=tk.BOTTOM, pady=10)
        self.update_time()

    def create_status_bar(self, parent):
        """Создание строки состояния"""
        status_frame = ttk.Frame(parent)
        status_frame.pack(fill=tk.X, pady=(5, 0))

        self.status_var = tk.StringVar()
        self.status_var.set("✅ Готов к работе")

        status_label = ttk.Label(
            status_frame,
            textvariable=self.status_var,
            relief=tk.SUNKEN,
            anchor=tk.W,
            padding=5
        )
        status_label.pack(side=tk.LEFT, fill=tk.X, expand=True)

        # Информация о количестве задач
        self.task_count_var = tk.StringVar(value="Задач: 0")
        count_label = ttk.Label(
            status_frame,
            textvariable=self.task_count_var,
            relief=tk.SUNKEN,
            padding=5
        )
        count_label.pack(side=tk.RIGHT)

    def lighten_color(self, color):
        """Осветляет цвет для эффекта наведения"""
        # Простая реализация для основных цветов
        if color == self.colors['accent']:
            return self.colors['accent_light']
        return color

    def load_tasks(self):
        """Загружает задачи"""
        self.tasks = DataManager.load_tasks()

    def save_tasks(self):
        """Сохраняет задачи"""
        DataManager.save_tasks(self.tasks)
        self.status_var.set("💾 Задачи сохранены")
        self.root.after(2000, lambda: self.status_var.set("✅ Готов к работе"))

    def update_task_list(self):
        """Обновляет отображение списка задач"""
        # Очищаем текущий список
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()

        # Фильтруем задачи по поиску
        filtered_tasks = self.filter_tasks_by_search()

        # Сортируем задачи
        filtered_tasks = self.sort_tasks(filtered_tasks)

        if not filtered_tasks:
            # Показываем сообщение, если нет задач
            empty_label = tk.Label(
                self.scrollable_frame,
                text="📭 Нет задач",
                font=("Arial", 12),
                fg='gray',
                pady=50
            )
            empty_label.pack(fill=tk.BOTH, expand=True)
        else:
            # Отображаем каждую задачу
            for i, task in enumerate(filtered_tasks, 1):
                self.create_task_widget(i, task)

        # Обновляем статистику
        self.update_task_stats()

    def create_task_widget(self, index, task):
        """Создает виджет для одной задачи"""
        # Контейнер задачи
        task_frame = tk.Frame(
            self.scrollable_frame,
            bg='white',
            relief=tk.RAISED,
            bd=1,
            padx=10,
            pady=5
        )
        task_frame.pack(fill=tk.X, pady=2)

        # Статус и заголовок
        status = "✅" if task.get('completed', False) else "⭕"
        title = task.get('title', 'Без названия')

        title_frame = tk.Frame(task_frame, bg='white')
        title_frame.pack(fill=tk.X)

        status_label = tk.Label(
            title_frame,
            text=status,
            font=("Arial", 12),
            bg='white'
        )
        status_label.pack(side=tk.LEFT, padx=(0, 5))

        title_label = tk.Label(
            title_frame,
            text=f"{index}. {title}",
            font=("Arial", 11, "bold" if not task.get('completed') else "normal"),
            bg='white',
            fg=self.colors['fg'] if not task.get('completed') else 'gray'
        )
        title_label.pack(side=tk.LEFT)

        # Дедлайн
        if task.get('deadline'):
            deadline_frame = tk.Frame(task_frame, bg='white')
            deadline_frame.pack(fill=tk.X, pady=(2, 0))

            deadline_label = tk.Label(
                deadline_frame,
                text=f"📅 {task['deadline']}",
                font=("Arial", 9),
                bg='white',
                fg=self.colors['warning']
            )
            deadline_label.pack(side=tk.LEFT)

        # Описание (если есть)
        if task.get('description'):
            desc_label = tk.Label(
                task_frame,
                text=f"📝 {task['description'][:50]}{'...' if len(task['description']) > 50 else ''}",
                font=("Arial", 9),
                bg='white',
                fg='gray',
                wraplength=400,
                justify=tk.LEFT
            )
            desc_label.pack(fill=tk.X, pady=(2, 0))

        # Дата создания
        if task.get('created_at'):
            date_label = tk.Label(
                task_frame,
                text=f"🕒 {task['created_at']}",
                font=("Arial", 8),
                bg='white',
                fg='lightgray'
            )
            date_label.pack(fill=tk.X, pady=(2, 0))

        # Двойной клик для редактирования
        for widget in [task_frame, status_label, title_label]:
            widget.bind('<Double-Button-1>', lambda e, t=task: self.edit_task_from_widget(t))

    def filter_tasks_by_search(self):
        """Фильтрует задачи по поисковому запросу"""
        search_text = self.search_var.get().lower()
        if not search_text:
            return self.tasks

        filtered = []
        for task in self.tasks:
            if (search_text in task.get('title', '').lower() or
                search_text in task.get('description', '').lower()):
                filtered.append(task)

        return filtered

    def sort_tasks(self, tasks):
        """Сортирует задачи"""
        sort_by = self.sort_var.get()

        if sort_by == "По дате":
            # Сортировка по дате создания (новые сверху)
            return sorted(tasks, key=lambda x: x.get('created_at', ''), reverse=True)
        elif sort_by == "По названию":
            return sorted(tasks, key=lambda x: x.get('title', '').lower())
        elif sort_by == "По статусу":
            # Невыполненные сверху
            return sorted(tasks, key=lambda x: (x.get('completed', True), x.get('title', '')))

        return tasks

    def update_task_stats(self):
        """Обновляет статистику задач в заголовке"""
        total = len(self.tasks)
        completed = sum(1 for task in self.tasks if task.get('completed', False))
        pending = total - completed

        self.total_tasks_var.set(f"Всего: {total}")
        self.completed_tasks_var.set(f"Выполнено: {completed}")
        self.pending_tasks_var.set(f"Осталось: {pending}")
        self.task_count_var.set(f"Задач: {total}")

    def update_statistics(self):
        """Обновляет детальную статистику (НОВЫЙ МОДУЛЬ)"""
        total = len(self.tasks)
        completed = sum(1 for task in self.tasks if task.get('completed', False))
        active = total - completed
        percent = (completed / total * 100) if total > 0 else 0

        # Обновляем карточки
        if hasattr(self, 'stats_total_label'):
            self.stats_total_label.config(text=str(total))
            self.stats_completed_label.config(text=str(completed))
            self.stats_active_label.config(text=str(active))

        # Обновляем прогресс бар
        self.progress_var.set(percent)
        self.progress_label.config(text=f"{percent:.1f}% выполнено")

        # Обновляем текстовую статистику
        self.stats_text.delete(1.0, tk.END)

        if not self.tasks:
            self.stats_text.insert(tk.END, "📭 Нет данных для статистики\n")
        else:
            # Общая статистика
            self.stats_text.insert(tk.END, "📊 ОБЩАЯ СТАТИСТИКА\n", "header")
            self.stats_text.insert(tk.END, "═"*40 + "\n")
            self.stats_text.insert(tk.END, f"Всего задач:     {total}\n")
            self.stats_text.insert(tk.END, f"Выполнено:       {completed}\n")
            self.stats_text.insert(tk.END, f"Активных:        {active}\n")
            self.stats_text.insert(tk.END, f"Процент:         {percent:.1f}%\n\n")

            # Дополнительная статистика
            with_deadline = sum(1 for task in self.tasks if task.get('deadline'))
            self.stats_text.insert(tk.END, "📈 ДОПОЛНИТЕЛЬНО\n", "header")
            self.stats_text.insert(tk.END, "═"*40 + "\n")
            self.stats_text.insert(tk.END, f"С дедлайном:     {with_deadline}\n")
            self.stats_text.insert(tk.END, f"Без дедлайна:    {total - with_deadline}\n\n")

            # Список задач
            self.stats_text.insert(tk.END, "📋 СПИСОК ЗАДАЧ\n", "header")
            self.stats_text.insert(tk.END, "═"*40 + "\n")
            for i, task in enumerate(self.tasks, 1):
                status = "✅" if task.get('completed') else "⭕"
                title = task.get('title', '')
                self.stats_text.insert(tk.END, f"{status} {i}. {title}\n")

        # Настраиваем теги для форматирования
        self.stats_text.tag_config("header", font=("Arial", 11, "bold"), foreground=self.colors['accent'])

        self.status_var.set("📊 Статистика обновлена")

    def update_time(self):
        """Обновляет время на вкладке 'О программе'"""
        current_time = datetime.now().strftime("%d.%m.%Y %H:%M:%S")
        if hasattr(self, 'time_label'):
            self.time_label.config(text=f"Текущее время: {current_time}")
        self.root.after(1000, self.update_time)

    def filter_tasks(self):
        """Фильтрует задачи по поиску"""
        self.update_task_list()

    def add_task(self):
        """Добавление новой задачи"""
        dialog = TaskDialog(self.root, "Добавление задачи")
        if dialog.result:
            new_task = {
                'id': datetime.now().timestamp(),
                'title': dialog.title,
                'description': dialog.description,
                'deadline': dialog.deadline,
                'completed': False,
                'created_at': datetime.now().strftime("%Y-%m-%d %H:%M")
            }
            self.tasks.append(new_task)
            self.save_tasks()
            self.update_task_list()
            self.update_statistics()
            self.status_var.set(f"✅ Задача '{dialog.title}' добавлена")

    def edit_task(self):
        """Редактирование выбранной задачи"""
        # В этой версии нужно выбрать задачу из списка
        # Для упрощения будем редактировать последнюю добавленную
        if not self.tasks:
            messagebox.showinfo("Информация", "Нет задач для редактирования")
            return

        # Находим выбранную задачу (в реальном приложении нужно определять по клику)
        # Пока просто редактируем последнюю
        task = self.tasks[-1]
        self.edit_task_from_widget(task)

    def edit_task_from_widget(self, task):
        """Редактирование задачи из виджета"""
        dialog = TaskDialog(self.root, "Редактирование задачи", task)
        if dialog.result:
            task['title'] = dialog.title
            task['description'] = dialog.description
            task['deadline'] = dialog.deadline
            self.save_tasks()
            self.update_task_list()
            self.update_statistics()
            self.status_var.set("✏️ Задача обновлена")

    def complete_task(self):
        """Отметка задачи как выполненной"""
        if not self.tasks:
            messagebox.showinfo("Информация", "Нет задач для отметки")
            return

        # Находим первую невыполненную задачу
        for task in reversed(self.tasks):
            if not task.get('completed', False):
                task['completed'] = True
                self.save_tasks()
                self.update_task_list()
                self.update_statistics()
                self.status_var.set(f"✅ Задача '{task['title']}' отмечена как выполненная")
                return

        messagebox.showinfo("Информация", "Все задачи уже выполнены!")

    def delete_task(self):
        """Удаление задачи"""
        if not self.tasks:
            messagebox.showinfo("Информация", "Нет задач для удаления")
            return

        # Удаляем последнюю задачу для простоты
        task = self.tasks[-1]
        if messagebox.askyesno("Подтверждение", f"Удалить задачу '{task['title']}'?"):
            del self.tasks[-1]
            self.save_tasks()
            self.update_task_list()
            self.update_statistics()
            self.status_var.set("🗑️ Задача удалена")

    def show_about(self):
        """Показывает информацию о программе"""
        self.notebook.select(self.about_frame)

# =============================================================================
# ДИАЛОГ ДОБАВЛЕНИЯ/РЕДАКТИРОВАНИЯ ЗАДАЧИ
# =============================================================================
class TaskDialog:
    def __init__(self, parent, title, task=None):
        self.result = False
        self.title = ""
        self.description = ""
        self.deadline = ""

        # Создаем диалоговое окно
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(title)
        self.dialog.geometry("450x350")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        self.dialog.resizable(False, False)

        # Центрируем окно
        self.dialog.update_idletasks()
        x = parent.winfo_rootx() + (parent.winfo_width() - self.dialog.winfo_width()) // 2
        y = parent.winfo_rooty() + (parent.winfo_height() - self.dialog.winfo_height()) // 2
        self.dialog.geometry(f"+{x}+{y}")

        # Основной контейнер
        main_frame = ttk.Frame(self.dialog, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Заголовок
        title_label = tk.Label(
            main_frame,
            text=title.upper(),
            font=("Arial", 12, "bold"),
            fg='#4CAF50'
        )
        title_label.pack(pady=(0, 15))

        # Форма
        form_frame = ttk.Frame(main_frame)
        form_frame.pack(fill=tk.BOTH, expand=True)

        # Название
        ttk.Label(form_frame, text="Название задачи:", font=("Arial", 10)).pack(anchor=tk.W, pady=(0, 2))
        self.title_entry = ttk.Entry(form_frame, width=50, font=("Arial", 10))
        self.title_entry.pack(fill=tk.X, pady=(0, 10))
        if task:
            self.title_entry.insert(0, task.get('title', ''))

        # Описание
        ttk.Label(form_frame, text="Описание:", font=("Arial", 10)).pack(anchor=tk.W, pady=(0, 2))
        self.desc_text = tk.Text(form_frame, height=5, width=50, font=("Arial", 10))
        self.desc_text.pack(fill=tk.X, pady=(0, 10))
        if task:
            self.desc_text.insert(1.0, task.get('description', ''))

        # Дедлайн
        ttk.Label(form_frame, text="Дедлайн (ГГГГ-ММ-ДД):", font=("Arial", 10)).pack(anchor=tk.W, pady=(0, 2))
        self.deadline_entry = ttk.Entry(form_frame, width=50, font=("Arial", 10))
        self.deadline_entry.pack(fill=tk.X, pady=(0, 10))
        if task and task.get('deadline'):
            self.deadline_entry.insert(0, task.get('deadline'))
        else:
            self.deadline_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))

        # Кнопки
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(15, 0))

        # Кнопка сохранения
        save_btn = tk.Button(
            button_frame,
            text="💾 Сохранить",
            command=self.save,
            bg='#4CAF50',
            fg='white',
            font=("Arial", 10, "bold"),
            padx=20,
            pady=8,
            relief=tk.FLAT,
            cursor="hand2"
        )
        save_btn.pack(side=tk.LEFT, padx=5)

        # Кнопка отмены
        cancel_btn = tk.Button(
            button_frame,
            text="✖ Отмена",
            command=self.cancel,
            bg='#f44336',
            fg='white',
            font=("Arial", 10, "bold"),
            padx=20,
            pady=8,
            relief=tk.FLAT,
            cursor="hand2"
        )
        cancel_btn.pack(side=tk.LEFT, padx=5)

        # Фокус на поле ввода
        self.title_entry.focus()

        # Обработка закрытия окна
        self.dialog.protocol("WM_DELETE_WINDOW", self.cancel)

        # Ожидание закрытия
        self.dialog.wait_window()

    def save(self):
        """Сохранение данных"""
        self.title = self.title_entry.get().strip()
        if not self.title:
            messagebox.showerror("Ошибка", "Название задачи не может быть пустым!")
            return

        self.description = self.desc_text.get(1.0, tk.END).strip()
        self.deadline = self.deadline_entry.get().strip()
        self.result = True
        self.dialog.destroy()

    def cancel(self):
        """Отмена"""
        self.dialog.destroy()

# =============================================================================
# ТОЧКА ВХОДА
# =============================================================================
if __name__ == "__main__":
    root = tk.Tk()
    app = OrganizerApp(root)
    root.mainloop()