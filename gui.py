import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog
from datetime import datetime
from database import Database
from auth import Auth
from materials import MaterialsManager
from incoming import IncomingManager
from outgoing import OutgoingManager
from requests import RequestManager
from reports import ReportsManager


class TechnoparkAppGUI:
    """Главный класс приложения с графическим интерфейсом"""

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("ИС Учет расходных материалов и комплектующих - Технопарк САФУ")
        self.root.geometry("1200x700")
        self.root.configure(bg='#F5F5F5')

        # Устанавливаем иконку (опционально)
        try:
            self.root.iconbitmap('icon.ico')
        except:
            pass

        # Инициализация БД и менеджеров
        self.db = Database()
        self.auth = None
        self.materials = None
        self.incoming = None
        self.outgoing = None
        self.requests = None
        self.reports = None

        self.current_user = None

        # Цветовая схема (из практической работы №6)
        self.colors = {
            'bg': '#F5F5F5',
            'primary': '#1E3A8A',
            'secondary': '#6B7280',
            'success': '#10B981',
            'danger': '#EF4444',
            'warning': '#F59E0B',
            'white': '#FFFFFF',
            'border': '#E5E7EB'
        }

        # Шрифты
        self.fonts = {
            'title': ('Roboto', 24, 'bold'),
            'heading': ('Roboto', 16, 'bold'),
            'normal': ('Roboto', 11),
            'small': ('Roboto', 9)
        }

        # Инициализация
        self.init_db()
        self.init_managers()

        # Показываем экран авторизации
        self.show_login_screen()

    def init_db(self):
        """Инициализация базы данных"""
        if self.db.connect():
            self.db.create_tables()
            self.db.insert_test_data()
            print("База данных инициализирована")

    def init_managers(self):
        """Инициализация менеджеров"""
        self.auth = Auth(self.db)
        self.materials = MaterialsManager(self.db)
        self.incoming = IncomingManager(self.db, self.auth)
        self.outgoing = OutgoingManager(self.db, self.auth)
        self.requests = RequestManager(self.db, self.auth)
        self.reports = ReportsManager(self.db)

    def clear_window(self):
        """Очистка главного окна"""
        for widget in self.root.winfo_children():
            widget.destroy()

    # ==================== ЭКРАН АВТОРИЗАЦИИ ====================

    def show_login_screen(self):
        """Экран входа в систему"""
        self.clear_window()

        # Центральный фрейм
        center_frame = tk.Frame(self.root, bg=self.colors['white'],
                                width=400, height=500,
                                relief='flat', bd=1,
                                highlightbackground=self.colors['border'],
                                highlightthickness=1)
        center_frame.place(relx=0.5, rely=0.5, anchor='center')
        center_frame.pack_propagate(False)

        # Логотип/Название
        tk.Label(center_frame, text="ТЕХНОПАРК САФУ",
                 font=self.fonts['title'],
                 fg=self.colors['primary'],
                 bg=self.colors['white']).pack(pady=(40, 10))

        tk.Label(center_frame, text="Информационная система учета расходных материалов",
                 font=self.fonts['small'],
                 fg=self.colors['secondary'],
                 bg=self.colors['white']).pack(pady=(0, 30))

        # Форма входа
        form_frame = tk.Frame(center_frame, bg=self.colors['white'])
        form_frame.pack(pady=20, padx=40, fill='x')

        tk.Label(form_frame, text="Логин", font=self.fonts['normal'],
                 bg=self.colors['white'], anchor='w').pack(fill='x')
        self.login_entry = tk.Entry(form_frame, font=self.fonts['normal'],
                                    bg=self.colors['white'],
                                    relief='solid', bd=1)
        self.login_entry.pack(fill='x', pady=(5, 15))

        tk.Label(form_frame, text="Пароль", font=self.fonts['normal'],
                 bg=self.colors['white'], anchor='w').pack(fill='x')
        self.password_entry = tk.Entry(form_frame, font=self.fonts['normal'],
                                       bg=self.colors['white'],
                                       show='•', relief='solid', bd=1)
        self.password_entry.pack(fill='x', pady=(5, 20))

        # Кнопка входа
        login_btn = tk.Button(form_frame, text="ВОЙТИ",
                              font=self.fonts['normal'],
                              bg=self.colors['primary'],
                              fg='white',
                              relief='flat',
                              padx=20, pady=8,
                              command=self.do_login)
        login_btn.pack(fill='x', pady=10)

        # Кнопка регистрации
        register_btn = tk.Button(form_frame, text="ЗАРЕГИСТРИРОВАТЬСЯ",
                                 font=self.fonts['normal'],
                                 bg=self.colors['success'],
                                 fg='white',
                                 relief='flat',
                                 padx=20, pady=8,
                                 command=self.show_register_screen)
        register_btn.pack(fill='x', pady=5)

        # Привязка Enter
        self.login_entry.bind('<Return>', lambda e: self.password_entry.focus())
        self.password_entry.bind('<Return>', lambda e: self.do_login())

        # Фокус на поле логина
        self.login_entry.focus()

    def do_login(self):
        """Выполнение входа"""
        login = self.login_entry.get()
        password = self.password_entry.get()

        success, result = self.auth.login(login, password)
        if success:
            self.current_user = result
            self.show_main_screen()
        else:
            messagebox.showerror("Ошибка", result)

    # ==================== ЭКРАН РЕГИСТРАЦИИ ====================

    def show_register_screen(self):
        """Экран регистрации нового пользователя"""
        self.clear_window()

        # Центральный фрейм
        center_frame = tk.Frame(self.root, bg=self.colors['white'],
                                width=450, height=620,
                                relief='flat', bd=1,
                                highlightbackground=self.colors['border'],
                                highlightthickness=1)
        center_frame.place(relx=0.5, rely=0.5, anchor='center')
        center_frame.pack_propagate(False)

        # Логотип/Название
        tk.Label(center_frame, text="ТЕХНОПАРК САФУ",
                 font=self.fonts['title'],
                 fg=self.colors['primary'],
                 bg=self.colors['white']).pack(pady=(20, 5))

        tk.Label(center_frame, text="Регистрация нового пользователя",
                 font=self.fonts['heading'],
                 fg=self.colors['secondary'],
                 bg=self.colors['white']).pack(pady=(0, 15))

        # Форма регистрации
        form_frame = tk.Frame(center_frame, bg=self.colors['white'])
        form_frame.pack(pady=10, padx=40, fill='x')

        # ФИО
        tk.Label(form_frame, text="ФИО *", font=self.fonts['normal'],
                 bg=self.colors['white'], anchor='w').pack(fill='x')
        self.reg_fullname_entry = tk.Entry(form_frame, font=self.fonts['normal'],
                                           bg=self.colors['white'],
                                           relief='solid', bd=1)
        self.reg_fullname_entry.pack(fill='x', pady=(5, 12))

        # Логин
        tk.Label(form_frame, text="Логин *", font=self.fonts['normal'],
                 bg=self.colors['white'], anchor='w').pack(fill='x')
        self.reg_login_entry = tk.Entry(form_frame, font=self.fonts['normal'],
                                        bg=self.colors['white'],
                                        relief='solid', bd=1)
        self.reg_login_entry.pack(fill='x', pady=(5, 12))

        # Пароль
        tk.Label(form_frame, text="Пароль *", font=self.fonts['normal'],
                 bg=self.colors['white'], anchor='w').pack(fill='x')
        self.reg_password_entry = tk.Entry(form_frame, font=self.fonts['normal'],
                                           bg=self.colors['white'],
                                           show='•', relief='solid', bd=1)
        self.reg_password_entry.pack(fill='x', pady=(5, 12))

        # Подтверждение пароля
        tk.Label(form_frame, text="Подтверждение пароля *", font=self.fonts['normal'],
                 bg=self.colors['white'], anchor='w').pack(fill='x')
        self.reg_confirm_entry = tk.Entry(form_frame, font=self.fonts['normal'],
                                          bg=self.colors['white'],
                                          show='•', relief='solid', bd=1)
        self.reg_confirm_entry.pack(fill='x', pady=(5, 12))

        # Роль
        tk.Label(form_frame, text="Роль", font=self.fonts['normal'],
                 bg=self.colors['white'], anchor='w').pack(fill='x')
        self.reg_role_combo = ttk.Combobox(form_frame, values=['student', 'manager'], width=30)
        self.reg_role_combo.set('student')
        self.reg_role_combo.pack(fill='x', pady=(5, 5))

        tk.Label(form_frame, text="* обязательные поля", font=self.fonts['small'],
                 bg=self.colors['white'], fg=self.colors['secondary']).pack(anchor='w', pady=(5, 0))

        # Дополнительные поля для студента (появляются при выборе роли)
        self.student_frame = tk.Frame(form_frame, bg=self.colors['white'])
        self.student_frame.pack(fill='x', pady=5)

        tk.Label(self.student_frame, text="Группа (для студентов):", font=self.fonts['small'],
                 bg=self.colors['white']).pack(anchor='w')
        self.reg_group_entry = tk.Entry(self.student_frame, font=self.fonts['normal'],
                                        bg=self.colors['white'], relief='solid', bd=1)
        self.reg_group_entry.pack(fill='x', pady=(2, 0))

        # Дополнительные поля для руководителя
        self.manager_frame = tk.Frame(form_frame, bg=self.colors['white'])
        tk.Label(self.manager_frame, text="Должность (для руководителя):", font=self.fonts['small'],
                 bg=self.colors['white']).pack(anchor='w')
        self.reg_position_entry = tk.Entry(self.manager_frame, font=self.fonts['normal'],
                                           bg=self.colors['white'], relief='solid', bd=1)
        self.reg_position_entry.pack(fill='x', pady=(2, 0))

        # Изначально показываем только поле группы (по умолчанию студент)
        self.manager_frame.pack_forget()

        # Обработчик смены роли
        def on_role_change(*args):
            role = self.reg_role_combo.get()
            if role == 'student':
                self.manager_frame.pack_forget()
                self.student_frame.pack(fill='x', pady=5)
            elif role == 'manager':
                self.student_frame.pack_forget()
                self.manager_frame.pack(fill='x', pady=5)
            else:
                self.student_frame.pack_forget()
                self.manager_frame.pack_forget()

        self.reg_role_combo.bind('<<ComboboxSelected>>', on_role_change)

        # Кнопки
        btn_frame = tk.Frame(form_frame, bg=self.colors['white'])
        btn_frame.pack(pady=20)

        register_btn = tk.Button(btn_frame, text="ЗАРЕГИСТРИРОВАТЬСЯ",
                                 font=self.fonts['normal'],
                                 bg=self.colors['success'],
                                 fg='white',
                                 relief='flat',
                                 padx=20, pady=8,
                                 command=self.do_register)
        register_btn.pack(side='left', padx=5)

        back_btn = tk.Button(btn_frame, text="НАЗАД К ВХОДУ",
                             font=self.fonts['normal'],
                             bg=self.colors['secondary'],
                             fg='white',
                             relief='flat',
                             padx=20, pady=8,
                             command=self.show_login_screen)
        back_btn.pack(side='left', padx=5)

        # Привязка Enter
        self.reg_fullname_entry.bind('<Return>', lambda e: self.reg_login_entry.focus())
        self.reg_login_entry.bind('<Return>', lambda e: self.reg_password_entry.focus())
        self.reg_password_entry.bind('<Return>', lambda e: self.reg_confirm_entry.focus())
        self.reg_confirm_entry.bind('<Return>', lambda e: self.do_register())

        # Фокус на поле ФИО
        self.reg_fullname_entry.focus()

    def do_register(self):
        """Выполнение регистрации нового пользователя"""
        full_name = self.reg_fullname_entry.get().strip()
        login = self.reg_login_entry.get().strip()
        password = self.reg_password_entry.get()
        confirm = self.reg_confirm_entry.get()
        role = self.reg_role_combo.get()

        # Проверка обязательных полей
        if not full_name:
            messagebox.showerror("Ошибка", "Введите ФИО")
            return
        if not login:
            messagebox.showerror("Ошибка", "Введите логин")
            return
        if not password:
            messagebox.showerror("Ошибка", "Введите пароль")
            return
        if password != confirm:
            messagebox.showerror("Ошибка", "Пароли не совпадают")
            return

        # Проверка длины пароля
        if len(password) < 4:
            messagebox.showerror("Ошибка", "Пароль должен содержать не менее 4 символов")
            return

        # Проверка логина на уникальность
        existing = self.db.fetch_all("SELECT id FROM users WHERE login = ?", (login,))
        if existing:
            messagebox.showerror("Ошибка", "Пользователь с таким логином уже существует")
            return

        # Дополнительные поля в зависимости от роли
        group = None
        position = None

        if role == 'student':
            group = self.reg_group_entry.get().strip() or "Не указана"
        elif role == 'manager':
            position = self.reg_position_entry.get().strip() or "Руководитель лаборатории"

        # Хеширование пароля
        hashed_password = self.auth.hash_password(password)

        # Вставка в БД
        try:
            self.db.execute_query("""
                INSERT INTO users (login, password, full_name, role, group_name, position)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (login, hashed_password, full_name, role, group, position))

            messagebox.showinfo("Успех",
                                f"Регистрация прошла успешно!\n\nЛогин: {login}\nРоль: {role}\n\nТеперь вы можете войти в систему.")
            self.show_login_screen()

        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось зарегистрировать пользователя: {e}")

    # ==================== ГЛАВНЫЙ ЭКРАН (ДАШБОРД) ====================

    def show_main_screen(self):
        """Главный экран после входа"""
        self.clear_window()

        role = self.current_user['role']
        role_names = {
            'admin': 'Администратор',
            'storekeeper': 'Кладовщик',
            'manager': 'Руководитель лаборатории',
            'student': 'Студент'
        }

        # Верхняя панель
        top_frame = tk.Frame(self.root, bg=self.colors['primary'], height=60)
        top_frame.pack(fill='x')
        top_frame.pack_propagate(False)

        tk.Label(top_frame, text="ИС Учет материалов",
                 font=self.fonts['heading'],
                 fg='white', bg=self.colors['primary']).pack(side='left', padx=20, pady=15)

        user_info = f"{self.current_user['full_name']} ({role_names.get(role, role)})"
        tk.Label(top_frame, text=user_info,
                 font=self.fonts['normal'],
                 fg='white', bg=self.colors['primary']).pack(side='right', padx=20, pady=15)

        # Кнопка выхода
        logout_btn = tk.Button(top_frame, text="Выход",
                               bg=self.colors['danger'], fg='white',
                               relief='flat', padx=15,
                               command=self.logout)
        logout_btn.pack(side='right', padx=10, pady=12)

        # Основной контент
        main_frame = tk.Frame(self.root, bg=self.colors['bg'])
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)

        # Заголовок
        tk.Label(main_frame, text=f"Добро пожаловать, {self.current_user['full_name']}!",
                 font=self.fonts['title'],
                 bg=self.colors['bg'], fg=self.colors['primary']).pack(anchor='w', pady=(0, 20))

        # Панель уведомлений (только для кладовщика и админа)
        if role in ['admin', 'storekeeper']:
            self.show_notifications_panel(main_frame)

        # Карточки-меню в зависимости от роли
        menu_frame = tk.Frame(main_frame, bg=self.colors['bg'])
        menu_frame.pack(fill='both', expand=True, pady=10)

        if role == 'admin':
            self.create_menu_card(menu_frame, "Справочники", "Управление материалами, поставщиками", 0, 0,
                                  self.show_references)
            self.create_menu_card(menu_frame, "Поступление", "Прием материалов на склад", 1, 0, self.show_incoming)
            self.create_menu_card(menu_frame, "Выдача", "Выдача материалов пользователям", 2, 0, self.show_outgoing)
            self.create_menu_card(menu_frame, "Заявки", "Обработка заявок студентов", 0, 1, self.show_requests)
            self.create_menu_card(menu_frame, "Отчеты", "Формирование отчетов", 1, 1, self.show_reports)
            self.create_menu_card(menu_frame, "Администрирование", "Управление пользователями", 2, 1, self.show_admin)

        elif role == 'storekeeper':
            self.create_menu_card(menu_frame, "Справочники", "Управление материалами", 0, 0, self.show_references)
            self.create_menu_card(menu_frame, "Поступление", "Прием материалов на склад", 1, 0, self.show_incoming)
            self.create_menu_card(menu_frame, "Выдача", "Выдача материалов", 2, 0, self.show_outgoing)
            self.create_menu_card(menu_frame, "Отчеты", "Формирование отчетов", 0, 1, self.show_reports)

        elif role == 'manager':
            self.create_menu_card(menu_frame, "Справочники", "Просмотр материалов", 0, 0, self.show_references)
            self.create_menu_card(menu_frame, "Согласование", "Согласование заявок", 1, 0, self.show_approve_requests)
            self.create_menu_card(menu_frame, "Отчеты", "Формирование отчетов", 2, 0, self.show_reports)

        elif role == 'student':
            self.create_menu_card(menu_frame, "Подать заявку", "Запрос на материалы", 0, 0, self.show_create_request)
            self.create_menu_card(menu_frame, "Мои заявки", "Статус моих заявок", 1, 0, self.show_my_requests)
            self.create_menu_card(menu_frame, "Наличие", "Просмотр остатков", 2, 0, self.show_materials)

        # Таблица последних операций (для всех)
        self.show_recent_operations(main_frame)

    def show_notifications_panel(self, parent):
        """Панель уведомлений о необходимости закупки"""
        # Получаем материалы с остатком ниже минимума
        materials = self.materials.get_all_materials()
        low_stock = [m for m in materials if m[4] <= m[5]]

        if low_stock:
            notif_frame = tk.Frame(parent, bg=self.colors['warning'], height=80)
            notif_frame.pack(fill='x', pady=(0, 20))
            notif_frame.pack_propagate(False)

            tk.Label(notif_frame, text="⚠ ВНИМАНИЕ! Требуется закупка материалов:",
                     font=self.fonts['normal'],
                     fg='white', bg=self.colors['warning']).pack(anchor='w', padx=15, pady=5)

            text = ", ".join([f"{m[1]} (остаток: {m[4]})" for m in low_stock[:3]])
            if len(low_stock) > 3:
                text += f" и еще {len(low_stock) - 3}"
            tk.Label(notif_frame, text=text,
                     font=self.fonts['small'],
                     fg='white', bg=self.colors['warning']).pack(anchor='w', padx=15)

    def create_menu_card(self, parent, title, description, col, row, command):
        """Создание карточки-меню"""
        card = tk.Frame(parent, bg=self.colors['white'],
                        relief='solid', bd=1,
                        highlightbackground=self.colors['border'],
                        highlightthickness=1,
                        width=200, height=150)
        card.grid(row=row, column=col, padx=15, pady=15, sticky='nsew')
        card.grid_propagate(False)

        tk.Label(card, text=title, font=self.fonts['heading'],
                 bg=self.colors['white'], fg=self.colors['primary']).pack(pady=(20, 10))
        tk.Label(card, text=description, font=self.fonts['small'],
                 bg=self.colors['white'], fg=self.colors['secondary']).pack()

        btn = tk.Button(card, text="Перейти →",
                        bg=self.colors['primary'], fg='white',
                        relief='flat', padx=10,
                        command=command)
        btn.pack(pady=15)

        # Эффект наведения
        def on_enter(e):
            card.configure(highlightbackground=self.colors['primary'])

        def on_leave(e):
            card.configure(highlightbackground=self.colors['border'])

        card.bind('<Enter>', on_enter)
        card.bind('<Leave>', on_leave)

    def show_recent_operations(self, parent):
        """Таблица последних операций"""
        # Получаем последние операции из БД
        operations = self.db.fetch_all("""
            SELECT operation_date, operation_type, description 
            FROM operations_log 
            ORDER BY operation_date DESC 
            LIMIT 5
        """)

        if operations:
            frame = tk.Frame(parent, bg=self.colors['white'],
                             relief='solid', bd=1,
                             highlightbackground=self.colors['border'],
                             highlightthickness=1)
            frame.pack(fill='x', pady=(20, 0))

            tk.Label(frame, text="Последние операции",
                     font=self.fonts['heading'],
                     bg=self.colors['white']).pack(anchor='w', padx=15, pady=10)

            # Таблица
            columns = ('date', 'type', 'description')
            tree = ttk.Treeview(frame, columns=columns, show='headings', height=5)
            tree.heading('date', text='Дата')
            tree.heading('type', text='Тип')
            tree.heading('description', text='Описание')
            tree.column('date', width=150)
            tree.column('type', width=100)
            tree.column('description', width=400)

            for op in operations:
                tree.insert('', 'end', values=op)

            tree.pack(fill='x', padx=15, pady=10)

    # ==================== ЭКРАН СПРАВОЧНИКОВ ====================

    def show_references(self):
        """Экран справочников"""
        self.clear_window()
        self.add_navigation_bar("Справочники")

        # Таблица материалов
        frame = tk.Frame(self.root, bg=self.colors['bg'])
        frame.pack(fill='both', expand=True, padx=20, pady=10)

        # Заголовок и кнопки
        top_frame = tk.Frame(frame, bg=self.colors['bg'])
        top_frame.pack(fill='x')

        tk.Label(top_frame, text="Материалы", font=self.fonts['heading'],
                 bg=self.colors['bg']).pack(side='left')

        btn_add = tk.Button(top_frame, text="+ Добавить",
                            bg=self.colors['success'], fg='white',
                            relief='flat', padx=15,
                            command=self.add_material_dialog)
        btn_add.pack(side='right', padx=5)

        # Поиск
        search_frame = tk.Frame(frame, bg=self.colors['bg'])
        search_frame.pack(fill='x', pady=10)

        tk.Label(search_frame, text="Поиск:", bg=self.colors['bg']).pack(side='left')
        self.search_entry = tk.Entry(search_frame, width=30)
        self.search_entry.pack(side='left', padx=10)
        tk.Button(search_frame, text="🔍 Найти", command=self.search_materials).pack(side='left')

        # Таблица
        columns = ('id', 'name', 'category', 'unit', 'stock', 'min', 'location')
        self.materials_tree = ttk.Treeview(frame, columns=columns, show='headings', height=15)

        self.materials_tree.heading('id', text='ID')
        self.materials_tree.heading('name', text='Наименование')
        self.materials_tree.heading('category', text='Категория')
        self.materials_tree.heading('unit', text='Ед.изм')
        self.materials_tree.heading('stock', text='Остаток')
        self.materials_tree.heading('min', text='Мин.')
        self.materials_tree.heading('location', text='Место хранения')

        self.materials_tree.column('id', width=40)
        self.materials_tree.column('name', width=200)
        self.materials_tree.column('category', width=120)
        self.materials_tree.column('unit', width=60)
        self.materials_tree.column('stock', width=80)
        self.materials_tree.column('min', width=60)
        self.materials_tree.column('location', width=150)

        self.materials_tree.pack(fill='both', expand=True)

        # Кнопки редактирования/удаления
        btn_frame = tk.Frame(frame, bg=self.colors['bg'])
        btn_frame.pack(fill='x', pady=10)

        tk.Button(btn_frame, text="Редактировать",
                  bg=self.colors['primary'], fg='white',
                  relief='flat', padx=15,
                  command=self.edit_material_dialog).pack(side='left', padx=5)
        tk.Button(btn_frame, text="Удалить",
                  bg=self.colors['danger'], fg='white',
                  relief='flat', padx=15,
                  command=self.delete_material).pack(side='left', padx=5)

        self.load_materials()

    def load_materials(self, search_text=None):
        """Загрузка материалов в таблицу"""
        if search_text:
            materials = self.materials.search_materials(search_text)
        else:
            materials = self.materials.get_all_materials()

        for item in self.materials_tree.get_children():
            self.materials_tree.delete(item)

        for m in materials:
            # Подсветка красным, если остаток ниже минимума
            tags = ('low',) if m[4] <= m[5] else ()
            self.materials_tree.insert('', 'end', values=m, tags=tags)

        self.materials_tree.tag_configure('low', background='#FFE4E4')

    def search_materials(self):
        """Поиск материалов"""
        self.load_materials(self.search_entry.get())

    def add_material_dialog(self):
        """Диалог добавления материала"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Добавление материала")
        dialog.geometry("400x350")
        dialog.configure(bg='white')
        dialog.transient(self.root)
        dialog.grab_set()

        tk.Label(dialog, text="Добавление нового материала",
                 font=self.fonts['heading'], bg='white').pack(pady=20)

        fields = {}
        for label, field in [("Наименование:", "name"), ("Категория:", "category"),
                             ("Единица измерения:", "unit"), ("Минимальный остаток:", "min_stock"),
                             ("Место хранения:", "location")]:
            frame = tk.Frame(dialog, bg='white')
            frame.pack(fill='x', padx=20, pady=5)
            tk.Label(frame, text=label, width=20, anchor='w', bg='white').pack(side='left')
            entry = tk.Entry(frame, width=25)
            entry.pack(side='left')
            fields[field] = entry

        def save():
            name = fields['name'].get()
            category = fields['category'].get()
            unit = fields['unit'].get()
            min_stock = fields['min_stock'].get()
            location = fields['location'].get()

            if not name:
                messagebox.showerror("Ошибка", "Введите наименование")
                return

            success, msg = self.materials.add_material(name, category, unit,
                                                       int(min_stock) if min_stock else 0, location)
            if success:
                messagebox.showinfo("Успех", msg)
                dialog.destroy()
                self.load_materials()
            else:
                messagebox.showerror("Ошибка", msg)

        tk.Button(dialog, text="Сохранить", bg=self.colors['success'],
                  fg='white', relief='flat', padx=20, command=save).pack(pady=20)

    def edit_material_dialog(self):
        """Диалог редактирования материала"""
        selected = self.materials_tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите материал")
            return

        values = self.materials_tree.item(selected[0])['values']
        material_id = values[0]

        dialog = tk.Toplevel(self.root)
        dialog.title("Редактирование материала")
        dialog.geometry("400x350")
        dialog.configure(bg='white')
        dialog.transient(self.root)
        dialog.grab_set()

        tk.Label(dialog, text="Редактирование материала",
                 font=self.fonts['heading'], bg='white').pack(pady=20)

        fields = {}
        for label, field, default in [("Наименование:", "name", values[1]),
                                      ("Категория:", "category", values[2]),
                                      ("Единица измерения:", "unit", values[3]),
                                      ("Минимальный остаток:", "min_stock", values[5]),
                                      ("Место хранения:", "location", values[6])]:
            frame = tk.Frame(dialog, bg='white')
            frame.pack(fill='x', padx=20, pady=5)
            tk.Label(frame, text=label, width=20, anchor='w', bg='white').pack(side='left')
            entry = tk.Entry(frame, width=25)
            entry.insert(0, str(default))
            entry.pack(side='left')
            fields[field] = entry

        def save():
            name = fields['name'].get()
            category = fields['category'].get()
            unit = fields['unit'].get()
            min_stock = fields['min_stock'].get()
            location = fields['location'].get()

            success, msg = self.materials.update_material(material_id, name, category, unit,
                                                          int(min_stock) if min_stock else 0, location)
            if success:
                messagebox.showinfo("Успех", msg)
                dialog.destroy()
                self.load_materials()
            else:
                messagebox.showerror("Ошибка", msg)

        tk.Button(dialog, text="Сохранить", bg=self.colors['success'],
                  fg='white', relief='flat', padx=20, command=save).pack(pady=20)

    def delete_material(self):
        """Удаление материала"""
        selected = self.materials_tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите материал")
            return

        values = self.materials_tree.item(selected[0])['values']
        if messagebox.askyesno("Подтверждение", f"Удалить материал '{values[1]}'?"):
            success, msg = self.materials.delete_material(values[0])
            if success:
                messagebox.showinfo("Успех", msg)
                self.load_materials()
            else:
                messagebox.showerror("Ошибка", msg)

    # ==================== ЭКРАН ПОСТУПЛЕНИЯ ====================

    def show_incoming(self):
        """Экран учета поступления"""
        self.clear_window()
        self.add_navigation_bar("Учет поступления")

        frame = tk.Frame(self.root, bg=self.colors['bg'])
        frame.pack(fill='both', expand=True, padx=20, pady=10)

        # Форма поступления
        form_frame = tk.LabelFrame(frame, text="Оформление поступления",
                                   font=self.fonts['heading'],
                                   bg=self.colors['white'], fg=self.colors['primary'])
        form_frame.pack(fill='x', pady=10)

        # Номер документа
        doc_frame = tk.Frame(form_frame, bg=self.colors['white'])
        doc_frame.pack(fill='x', padx=15, pady=10)
        tk.Label(doc_frame, text="Номер документа:", bg=self.colors['white']).pack(side='left')
        self.doc_number_entry = tk.Entry(doc_frame, width=20)
        self.doc_number_entry.pack(side='left', padx=10)

        # Выбор поставщика
        supplier_frame = tk.Frame(form_frame, bg=self.colors['white'])
        supplier_frame.pack(fill='x', padx=15, pady=5)
        tk.Label(supplier_frame, text="Поставщик:", bg=self.colors['white']).pack(side='left')
        self.supplier_combo = ttk.Combobox(supplier_frame, width=30)
        self.supplier_combo.pack(side='left', padx=10)
        self.load_suppliers()

        # Таблица позиций
        items_frame = tk.LabelFrame(form_frame, text="Позиции поступления",
                                    font=self.fonts['normal'],
                                    bg=self.colors['white'])
        items_frame.pack(fill='x', padx=15, pady=10)

        # Выбор материала
        select_frame = tk.Frame(items_frame, bg=self.colors['white'])
        select_frame.pack(fill='x', padx=10, pady=5)
        tk.Label(select_frame, text="Материал:", bg=self.colors['white']).pack(side='left')
        self.material_combo = ttk.Combobox(select_frame, width=30)
        self.material_combo.pack(side='left', padx=10)
        self.load_materials_combo()

        tk.Label(select_frame, text="Кол-во:", bg=self.colors['white']).pack(side='left', padx=(20, 0))
        self.quantity_entry = tk.Entry(select_frame, width=10)
        self.quantity_entry.pack(side='left', padx=5)

        tk.Label(select_frame, text="Цена:", bg=self.colors['white']).pack(side='left', padx=(20, 0))
        self.price_entry = tk.Entry(select_frame, width=10)
        self.price_entry.pack(side='left', padx=5)

        tk.Button(select_frame, text="Добавить", bg=self.colors['primary'],
                  fg='white', command=self.add_incoming_item).pack(side='left', padx=10)

        # Список добавленных позиций
        self.incoming_items = []
        self.items_tree = ttk.Treeview(items_frame, columns=('name', 'qty', 'price'),
                                       show='headings', height=5)
        self.items_tree.heading('name', text='Материал')
        self.items_tree.heading('qty', text='Кол-во')
        self.items_tree.heading('price', text='Цена')
        self.items_tree.pack(fill='x', padx=10, pady=10)

        # Кнопки
        btn_frame = tk.Frame(form_frame, bg=self.colors['white'])
        btn_frame.pack(pady=15)
        tk.Button(btn_frame, text="Оформить поступление", bg=self.colors['success'],
                  fg='white', relief='flat', padx=20, command=self.save_incoming).pack(side='left', padx=5)
        tk.Button(btn_frame, text="Очистить", bg=self.colors['secondary'],
                  fg='white', relief='flat', padx=20, command=self.clear_incoming).pack(side='left', padx=5)

    def load_suppliers(self):
        """Загрузка поставщиков в комбобокс"""
        suppliers = self.incoming.get_all_suppliers()
        self.supplier_combo['values'] = [f"{s[0]} - {s[1]}" for s in suppliers]

    def load_materials_combo(self):
        """Загрузка материалов в комбобокс"""
        materials = self.materials.get_all_materials()
        self.material_combo['values'] = [f"{m[0]} - {m[1]} (остаток: {m[4]})" for m in materials]

    def add_incoming_item(self):
        """Добавление позиции в список поступления"""
        material = self.material_combo.get()
        quantity = self.quantity_entry.get()
        price = self.price_entry.get()

        if not material or not quantity:
            messagebox.showwarning("Внимание", "Выберите материал и укажите количество")
            return

        try:
            material_id = int(material.split(' - ')[0])
            qty = int(quantity)
            pr = float(price) if price else 0
        except:
            messagebox.showerror("Ошибка", "Неверный формат данных")
            return

        self.incoming_items.append((material_id, qty, pr))
        self.items_tree.insert('', 'end', values=(material, qty, pr))

        self.quantity_entry.delete(0, tk.END)
        self.price_entry.delete(0, tk.END)

    def clear_incoming(self):
        """Очистка формы поступления"""
        self.incoming_items = []
        for item in self.items_tree.get_children():
            self.items_tree.delete(item)
        self.doc_number_entry.delete(0, tk.END)

    def save_incoming(self):
        """Сохранение документа поступления"""
        doc_number = self.doc_number_entry.get()
        supplier = self.supplier_combo.get()

        if not doc_number or not supplier:
            messagebox.showwarning("Внимание", "Заполните номер документа и выберите поставщика")
            return

        if not self.incoming_items:
            messagebox.showwarning("Внимание", "Добавьте хотя бы одну позицию")
            return

        supplier_id = int(supplier.split(' - ')[0])

        success, result = self.incoming.create_incoming_doc(doc_number, supplier_id, self.incoming_items)

        if success:
            messagebox.showinfo("Успех", f"Поступление оформлено. Документ №{result}")
            self.clear_incoming()
            self.show_main_screen()
        else:
            messagebox.showerror("Ошибка", "Не удалось оформить поступление")

    # ==================== ЭКРАН ВЫДАЧИ ====================

    def show_outgoing(self):
        """Экран выдачи материалов"""
        self.clear_window()
        self.add_navigation_bar("Выдача материалов")

        frame = tk.Frame(self.root, bg=self.colors['bg'])
        frame.pack(fill='both', expand=True, padx=20, pady=10)

        form_frame = tk.LabelFrame(frame, text="Оформление выдачи",
                                   font=self.fonts['heading'],
                                   bg=self.colors['white'], fg=self.colors['primary'])
        form_frame.pack(fill='x', pady=10)

        # Получатель
        user_frame = tk.Frame(form_frame, bg=self.colors['white'])
        user_frame.pack(fill='x', padx=15, pady=10)
        tk.Label(user_frame, text="Получатель:", bg=self.colors['white']).pack(side='left')
        self.user_combo = ttk.Combobox(user_frame, width=30)
        self.user_combo.pack(side='left', padx=10)
        self.load_users()

        # Дата возврата
        return_frame = tk.Frame(form_frame, bg=self.colors['white'])
        return_frame.pack(fill='x', padx=15, pady=5)
        tk.Label(return_frame, text="Дата возврата (для инструментов):", bg=self.colors['white']).pack(side='left')
        self.return_date_entry = tk.Entry(return_frame, width=15)
        self.return_date_entry.pack(side='left', padx=10)
        tk.Label(return_frame, text="(ГГГГ-ММ-ДД)", font=self.fonts['small'],
                 bg=self.colors['white'], fg=self.colors['secondary']).pack(side='left')

        # Таблица позиций
        items_frame = tk.LabelFrame(form_frame, text="Позиции выдачи",
                                    font=self.fonts['normal'],
                                    bg=self.colors['white'])
        items_frame.pack(fill='x', padx=15, pady=10)

        select_frame = tk.Frame(items_frame, bg=self.colors['white'])
        select_frame.pack(fill='x', padx=10, pady=5)
        tk.Label(select_frame, text="Материал:", bg=self.colors['white']).pack(side='left')
        self.out_material_combo = ttk.Combobox(select_frame, width=30)
        self.out_material_combo.pack(side='left', padx=10)
        self.load_available_materials()

        tk.Label(select_frame, text="Кол-во:", bg=self.colors['white']).pack(side='left', padx=(20, 0))
        self.out_quantity_entry = tk.Entry(select_frame, width=10)
        self.out_quantity_entry.pack(side='left', padx=5)

        tk.Button(select_frame, text="Добавить", bg=self.colors['primary'],
                  fg='white', command=self.add_outgoing_item).pack(side='left', padx=10)

        self.outgoing_items = []
        self.out_items_tree = ttk.Treeview(items_frame, columns=('name', 'qty', 'available'),
                                           show='headings', height=5)
        self.out_items_tree.heading('name', text='Материал')
        self.out_items_tree.heading('qty', text='Кол-во')
        self.out_items_tree.heading('available', text='Доступно')
        self.out_items_tree.pack(fill='x', padx=10, pady=10)

        btn_frame = tk.Frame(form_frame, bg=self.colors['white'])
        btn_frame.pack(pady=15)
        tk.Button(btn_frame, text="Оформить выдачу", bg=self.colors['success'],
                  fg='white', relief='flat', padx=20, command=self.save_outgoing).pack(side='left', padx=5)

    def load_users(self):
        """Загрузка пользователей"""
        users = self.outgoing.get_all_users()
        self.user_combo['values'] = [f"{u[0]} - {u[1]} ({u[2]})" for u in users]

    def load_available_materials(self):
        """Загрузка материалов в наличии"""
        materials = self.outgoing.get_materials_with_stock()
        self.out_material_combo['values'] = [f"{m[0]} - {m[1]} (остаток: {m[3]} {m[2]})" for m in materials]

    def add_outgoing_item(self):
        """Добавление позиции в выдачу"""
        material = self.out_material_combo.get()
        quantity = self.out_quantity_entry.get()

        if not material or not quantity:
            messagebox.showwarning("Внимание", "Выберите материал и укажите количество")
            return

        try:
            material_id = int(material.split(' - ')[0])
            qty = int(quantity)
            available = int(material.split('остаток: ')[1].split(' ')[0])
        except:
            messagebox.showerror("Ошибка", "Неверный формат данных")
            return

        if qty > available:
            messagebox.showwarning("Недостаточно", f"Доступно только {available} шт.")
            return

        self.outgoing_items.append((material_id, qty))
        self.out_items_tree.insert('', 'end', values=(material, qty, available))
        self.out_quantity_entry.delete(0, tk.END)

    def save_outgoing(self):
        """Сохранение документа выдачи"""
        user = self.user_combo.get()
        return_date = self.return_date_entry.get() or None

        if not user:
            messagebox.showwarning("Внимание", "Выберите получателя")
            return

        if not self.outgoing_items:
            messagebox.showwarning("Внимание", "Добавьте хотя бы одну позицию")
            return

        user_id = int(user.split(' - ')[0])
        responsible_id = self.current_user['id']

        success, result = self.outgoing.create_outgoing_doc(user_id, responsible_id,
                                                            self.outgoing_items, return_date)

        if success:
            messagebox.showinfo("Успех", f"Выдача оформлена. Документ №{result}")
            self.show_main_screen()
        else:
            messagebox.showerror("Ошибка", f"Не удалось оформить выдачу: {result}")

    # ==================== ЭКРАН ЗАЯВОК ====================

    def show_requests(self):
        """Экран заявок"""
        self.clear_window()
        self.add_navigation_bar("Заявки")

        frame = tk.Frame(self.root, bg=self.colors['bg'])
        frame.pack(fill='both', expand=True, padx=20, pady=10)

        # Таблица заявок
        columns = ('id', 'date', 'user', 'purpose', 'status')
        self.requests_tree = ttk.Treeview(frame, columns=columns, show='headings', height=15)
        self.requests_tree.heading('id', text='№')
        self.requests_tree.heading('date', text='Дата')
        self.requests_tree.heading('user', text='Заявитель')
        self.requests_tree.heading('purpose', text='Цель')
        self.requests_tree.heading('status', text='Статус')

        self.requests_tree.pack(fill='both', expand=True)

        # Кнопки
        btn_frame = tk.Frame(frame, bg=self.colors['bg'])
        btn_frame.pack(fill='x', pady=10)

        tk.Button(btn_frame, text="Согласовать", bg=self.colors['success'],
                  fg='white', command=self.approve_selected).pack(side='left', padx=5)
        tk.Button(btn_frame, text="Отклонить", bg=self.colors['danger'],
                  fg='white', command=self.reject_selected).pack(side='left', padx=5)
        tk.Button(btn_frame, text="Обновить", bg=self.colors['primary'],
                  fg='white', command=self.load_requests).pack(side='left', padx=5)

        self.load_requests()

    def load_requests(self):
        """Загрузка заявок"""
        for item in self.requests_tree.get_children():
            self.requests_tree.delete(item)

        requests = self.requests.get_requests_by_status('pending')
        for r in requests:
            self.requests_tree.insert('', 'end', values=r)

    def approve_selected(self):
        """Согласование выбранной заявки"""
        selected = self.requests_tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите заявку")
            return

        values = self.requests_tree.item(selected[0])['values']
        request_id = values[0]

        success, msg = self.requests.approve_request(request_id)
        if success:
            messagebox.showinfo("Успех", msg)
            self.load_requests()
        else:
            messagebox.showerror("Ошибка", msg)

    def reject_selected(self):
        """Отклонение выбранной заявки"""
        selected = self.requests_tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите заявку")
            return

        values = self.requests_tree.item(selected[0])['values']
        request_id = values[0]

        reason = simpledialog.askstring("Причина отказа", "Укажите причину отказа:")
        if reason:
            success, msg = self.requests.reject_request(request_id, reason)
            if success:
                messagebox.showinfo("Успех", msg)
                self.load_requests()
            else:
                messagebox.showerror("Ошибка", msg)

    # ==================== ЭКРАН ОТЧЕТОВ ====================

    def show_reports(self):
        """Экран отчетов"""
        self.clear_window()
        self.add_navigation_bar("Отчеты")

        frame = tk.Frame(self.root, bg=self.colors['bg'])
        frame.pack(fill='both', expand=True, padx=20, pady=10)

        # Выбор отчета
        report_frame = tk.LabelFrame(frame, text="Выбор отчета",
                                     font=self.fonts['heading'],
                                     bg=self.colors['white'])
        report_frame.pack(fill='x', pady=10)

        self.report_type = tk.StringVar(value="stock")

        tk.Radiobutton(report_frame, text="Остатки материалов", variable=self.report_type,
                       value="stock", bg=self.colors['white']).pack(anchor='w', padx=15, pady=5)
        tk.Radiobutton(report_frame, text="Движение за период", variable=self.report_type,
                       value="movement", bg=self.colors['white']).pack(anchor='w', padx=15, pady=5)
        tk.Radiobutton(report_frame, text="Задолженности", variable=self.report_type,
                       value="debt", bg=self.colors['white']).pack(anchor='w', padx=15, pady=5)

        # Период (для отчета о движении)
        period_frame = tk.Frame(report_frame, bg=self.colors['white'])
        period_frame.pack(fill='x', padx=15, pady=10)

        tk.Label(period_frame, text="Дата начала:", bg=self.colors['white']).pack(side='left')
        self.start_date_entry = tk.Entry(period_frame, width=12)
        self.start_date_entry.insert(0, datetime.now().strftime("%Y-%m-01"))
        self.start_date_entry.pack(side='left', padx=5)

        tk.Label(period_frame, text="Дата конца:", bg=self.colors['white']).pack(side='left', padx=(20, 0))
        self.end_date_entry = tk.Entry(period_frame, width=12)
        self.end_date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.end_date_entry.pack(side='left', padx=5)

        # Кнопки
        btn_frame = tk.Frame(report_frame, bg=self.colors['white'])
        btn_frame.pack(pady=15)
        tk.Button(btn_frame, text="Сформировать", bg=self.colors['primary'],
                  fg='white', relief='flat', padx=20, command=self.generate_report).pack(side='left', padx=5)
        tk.Button(btn_frame, text="Экспорт в CSV", bg=self.colors['success'],
                  fg='white', relief='flat', padx=20, command=self.export_report).pack(side='left', padx=5)

        # Результат
        result_frame = tk.LabelFrame(frame, text="Результат",
                                     font=self.fonts['heading'],
                                     bg=self.colors['white'])
        result_frame.pack(fill='both', expand=True, pady=10)

        self.report_text = tk.Text(result_frame, wrap='none', font=self.fonts['normal'])
        self.report_text.pack(fill='both', expand=True, padx=10, pady=10)

        # Скроллбары
        scroll_y = tk.Scrollbar(result_frame, command=self.report_text.yview)
        scroll_y.pack(side='right', fill='y')
        scroll_x = tk.Scrollbar(result_frame, command=self.report_text.xview, orient='horizontal')
        scroll_x.pack(side='bottom', fill='x')
        self.report_text.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)

    def generate_report(self):
        """Генерация отчета"""
        report_type = self.report_type.get()
        self.report_text.delete(1.0, tk.END)

        if report_type == 'stock':
            data = self.reports.get_stock_report()
            self.report_text.insert(tk.END, "ОТЧЕТ ОБ ОСТАТКАХ МАТЕРИАЛОВ\n")
            self.report_text.insert(tk.END, "=" * 60 + "\n")
            self.report_text.insert(tk.END, f"{'ID':<4} {'Наименование':<25} {'Остаток':<10} {'Статус'}\n")
            self.report_text.insert(tk.END, "-" * 60 + "\n")
            for row in data:
                status = "⚠ Требуется закупка" if row[4] <= row[5] else "✓ В наличии"
                self.report_text.insert(tk.END, f"{row[0]:<4} {row[1]:<25} {row[4]:<10} {status}\n")

        elif report_type == 'movement':
            start = self.start_date_entry.get()
            end = self.end_date_entry.get()
            data = self.reports.get_movement_report(start, end)
            self.report_text.insert(tk.END, f"ОТЧЕТ О ДВИЖЕНИИ МАТЕРИАЛОВ\n")
            self.report_text.insert(tk.END, f"Период: {start} - {end}\n")
            self.report_text.insert(tk.END, "=" * 60 + "\n")
            self.report_text.insert(tk.END, "ПОСТУПЛЕНИЯ:\n")
            for row in data['incoming']:
                self.report_text.insert(tk.END, f"  {row[1]}: +{row[2]}\n")
            self.report_text.insert(tk.END, "\nВЫДАЧИ:\n")
            for row in data['outgoing']:
                self.report_text.insert(tk.END, f"  {row[1]}: -{row[2]}\n")

        elif report_type == 'debt':
            data = self.reports.get_debt_report()
            self.report_text.insert(tk.END, "ОТЧЕТ О ЗАДОЛЖЕННОСТЯХ\n")
            self.report_text.insert(tk.END, "=" * 60 + "\n")
            if not data:
                self.report_text.insert(tk.END, "Нет просроченных возвратов\n")
            else:
                for row in data:
                    self.report_text.insert(tk.END,
                                            f"{row[1]} - {row[2]}: {row[3]} ({row[4]} шт.) - вернуть до {row[5]}\n")

    def export_report(self):
        """Экспорт отчета в CSV"""
        filename = filedialog.asksaveasfilename(defaultextension=".csv",
                                                filetypes=[("CSV files", "*.csv")])
        if filename:
            report_type = self.report_type.get()
            if report_type == 'stock':
                data = self.reports.get_stock_report()
                success, msg = self.reports.export_to_csv(data, filename)
            elif report_type == 'debt':
                data = self.reports.get_debt_report()
                success, msg = self.reports.export_to_csv(data, filename)
            else:
                start = self.start_date_entry.get()
                end = self.end_date_entry.get()
                data = self.reports.get_requests_report(start, end)
                success, msg = self.reports.export_to_csv(data, filename)

            messagebox.showinfo("Экспорт", msg)

    # ==================== ЭКРАН СТУДЕНТА ====================

    def show_create_request(self):
        """Создание заявки (для студента)"""
        self.clear_window()
        self.add_navigation_bar("Подача заявки")

        frame = tk.Frame(self.root, bg=self.colors['bg'])
        frame.pack(fill='both', expand=True, padx=20, pady=10)

        form_frame = tk.LabelFrame(frame, text="Новая заявка",
                                   font=self.fonts['heading'],
                                   bg=self.colors['white'], fg=self.colors['primary'])
        form_frame.pack(fill='x', pady=10)

        # Цель
        purpose_frame = tk.Frame(form_frame, bg=self.colors['white'])
        purpose_frame.pack(fill='x', padx=15, pady=10)
        tk.Label(purpose_frame, text="Проект/Цель:", bg=self.colors['white']).pack(side='left')
        self.purpose_entry = tk.Entry(purpose_frame, width=40)
        self.purpose_entry.pack(side='left', padx=10)

        # Позиции
        items_frame = tk.LabelFrame(form_frame, text="Материалы",
                                    font=self.fonts['normal'],
                                    bg=self.colors['white'])
        items_frame.pack(fill='x', padx=15, pady=10)

        select_frame = tk.Frame(items_frame, bg=self.colors['white'])
        select_frame.pack(fill='x', padx=10, pady=5)
        tk.Label(select_frame, text="Материал:", bg=self.colors['white']).pack(side='left')
        self.req_material_combo = ttk.Combobox(select_frame, width=40)
        self.req_material_combo.pack(side='left', padx=10)
        self.load_materials_for_request()

        tk.Label(select_frame, text="Кол-во:", bg=self.colors['white']).pack(side='left', padx=(20, 0))
        self.req_quantity_entry = tk.Entry(select_frame, width=10)
        self.req_quantity_entry.pack(side='left', padx=5)

        tk.Button(select_frame, text="Добавить", bg=self.colors['primary'],
                  fg='white', command=self.add_request_item).pack(side='left', padx=10)

        self.request_items = []
        self.req_items_tree = ttk.Treeview(items_frame, columns=('name', 'qty', 'available'),
                                           show='headings', height=5)
        self.req_items_tree.heading('name', text='Материал')
        self.req_items_tree.heading('qty', text='Кол-во')
        self.req_items_tree.heading('available', text='Доступно')
        self.req_items_tree.pack(fill='x', padx=10, pady=10)

        btn_frame = tk.Frame(form_frame, bg=self.colors['white'])
        btn_frame.pack(pady=15)
        tk.Button(btn_frame, text="Отправить заявку", bg=self.colors['success'],
                  fg='white', relief='flat', padx=20, command=self.save_request).pack(side='left', padx=5)
        tk.Button(btn_frame, text="Очистить", bg=self.colors['secondary'],
                  fg='white', relief='flat', padx=20, command=self.clear_request).pack(side='left', padx=5)

    def load_materials_for_request(self):
        """Загрузка материалов для заявки"""
        materials = self.materials.get_all_materials()
        self.req_material_combo['values'] = [f"{m[0]} - {m[1]} (остаток: {m[4]} {m[3]})" for m in materials]

    def add_request_item(self):
        """Добавление позиции в заявку"""
        material = self.req_material_combo.get()
        quantity = self.req_quantity_entry.get()

        if not material or not quantity:
            messagebox.showwarning("Внимание", "Выберите материал и укажите количество")
            return

        try:
            material_id = int(material.split(' - ')[0])
            qty = int(quantity)
            available = int(material.split('остаток: ')[1].split(' ')[0])
        except:
            messagebox.showerror("Ошибка", "Неверный формат данных")
            return

        self.request_items.append((material_id, qty))
        self.req_items_tree.insert('', 'end', values=(material, qty, available))
        self.req_quantity_entry.delete(0, tk.END)

    def clear_request(self):
        """Очистка заявки"""
        self.request_items = []
        for item in self.req_items_tree.get_children():
            self.req_items_tree.delete(item)
        self.purpose_entry.delete(0, tk.END)

    def save_request(self):
        """Сохранение заявки"""
        purpose = self.purpose_entry.get()

        if not purpose:
            messagebox.showwarning("Внимание", "Укажите цель использования")
            return

        if not self.request_items:
            messagebox.showwarning("Внимание", "Добавьте хотя бы одну позицию")
            return

        user_id = self.current_user['id']
        success, result = self.requests.create_request(user_id, purpose, self.request_items)

        if success:
            messagebox.showinfo("Успех", f"Заявка №{result} успешно подана")
            self.show_main_screen()
        else:
            messagebox.showerror("Ошибка", "Не удалось подать заявку")

    def show_my_requests(self):
        """Просмотр своих заявок"""
        self.clear_window()
        self.add_navigation_bar("Мои заявки")

        frame = tk.Frame(self.root, bg=self.colors['bg'])
        frame.pack(fill='both', expand=True, padx=20, pady=10)

        columns = ('id', 'date', 'status', 'purpose')
        tree = ttk.Treeview(frame, columns=columns, show='headings', height=15)
        tree.heading('id', text='№')
        tree.heading('date', text='Дата')
        tree.heading('status', text='Статус')
        tree.heading('purpose', text='Цель')
        tree.pack(fill='both', expand=True)

        requests = self.requests.get_requests_by_user(self.current_user['id'])
        for r in requests:
            tree.insert('', 'end', values=r)

    def show_materials(self):
        """Просмотр материалов (для студента)"""
        self.show_references()

    def show_approve_requests(self):
        """Согласование заявок (для руководителя)"""
        self.show_requests()

    def show_admin(self):
        """Экран администрирования"""
        self.clear_window()
        self.add_navigation_bar("Администрирование")

        frame = tk.Frame(self.root, bg=self.colors['bg'])
        frame.pack(fill='both', expand=True, padx=20, pady=10)

        # Пользователи
        user_frame = tk.LabelFrame(frame, text="Пользователи", font=self.fonts['heading'],
                                   bg=self.colors['white'])
        user_frame.pack(fill='x', pady=10)

        columns = ('id', 'login', 'full_name', 'role')
        self.users_tree = ttk.Treeview(user_frame, columns=columns, show='headings', height=6)
        self.users_tree.heading('id', text='ID')
        self.users_tree.heading('login', text='Логин')
        self.users_tree.heading('full_name', text='ФИО')
        self.users_tree.heading('role', text='Роль')
        self.users_tree.pack(fill='x', padx=10, pady=10)

        self.load_users_table()

        btn_frame = tk.Frame(user_frame, bg=self.colors['white'])
        btn_frame.pack(pady=10)
        tk.Button(btn_frame, text="Добавить пользователя", bg=self.colors['success'],
                  fg='white', command=self.add_user_dialog).pack(side='left', padx=5)
        tk.Button(btn_frame, text="Сбросить пароль", bg=self.colors['warning'],
                  fg='white', command=self.reset_password).pack(side='left', padx=5)
        tk.Button(btn_frame, text="Удалить", bg=self.colors['danger'],
                  fg='white', command=self.delete_user).pack(side='left', padx=5)

        # Настройки
        settings_frame = tk.LabelFrame(frame, text="Настройки системы", font=self.fonts['heading'],
                                       bg=self.colors['white'])
        settings_frame.pack(fill='x', pady=10)

        tk.Label(settings_frame, text="Резервное копирование:", bg=self.colors['white']).pack(anchor='w', padx=15,
                                                                                              pady=5)
        tk.Button(settings_frame, text="Создать резервную копию", bg=self.colors['primary'],
                  fg='white', command=self.backup_db).pack(anchor='w', padx=15, pady=5)

    def load_users_table(self):
        """Загрузка пользователей в таблицу"""
        users = self.db.fetch_all("SELECT id, login, full_name, role FROM users")
        for item in self.users_tree.get_children():
            self.users_tree.delete(item)
        for u in users:
            self.users_tree.insert('', 'end', values=u)

    def add_user_dialog(self):
        """Диалог добавления пользователя"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Добавление пользователя")
        dialog.geometry("350x400")
        dialog.configure(bg='white')

        fields = {}
        for label, field in [("Логин:", "login"), ("Пароль:", "password"),
                             ("ФИО:", "full_name"), ("Роль:", "role")]:
            frame = tk.Frame(dialog, bg='white')
            frame.pack(fill='x', padx=20, pady=5)
            tk.Label(frame, text=label, width=15, anchor='w', bg='white').pack(side='left')
            if field == 'role':
                entry = ttk.Combobox(frame, values=['admin', 'storekeeper', 'manager', 'student'])
                entry.set('student')
            else:
                entry = tk.Entry(frame, width=20)
                if field == 'password':
                    entry = tk.Entry(frame, width=20, show='•')
            entry.pack(side='left')
            fields[field] = entry

        # Дополнительные поля
        group_frame = tk.Frame(dialog, bg='white')
        group_frame.pack(fill='x', padx=20, pady=5)
        tk.Label(group_frame, text="Группа:", width=15, anchor='w', bg='white').pack(side='left')
        group_entry = tk.Entry(group_frame, width=20)
        group_entry.pack(side='left')
        fields['group'] = group_entry

        position_frame = tk.Frame(dialog, bg='white')
        position_frame.pack(fill='x', padx=20, pady=5)
        tk.Label(position_frame, text="Должность:", width=15, anchor='w', bg='white').pack(side='left')
        position_entry = tk.Entry(position_frame, width=20)
        position_entry.pack(side='left')
        fields['position'] = position_entry

        def save():
            login = fields['login'].get()
            password = fields['password'].get()
            full_name = fields['full_name'].get()
            role = fields['role'].get()
            group = fields['group'].get() or None
            position = fields['position'].get() or None

            if not all([login, password, full_name, role]):
                messagebox.showerror("Ошибка", "Заполните обязательные поля")
                return

            # Проверка на существование логина
            existing = self.db.fetch_all("SELECT id FROM users WHERE login = ?", (login,))
            if existing:
                messagebox.showerror("Ошибка", "Логин уже существует")
                return

            hashed_pass = self.auth.hash_password(password)
            success = self.db.execute_query(
                "INSERT INTO users (login, password, full_name, role, group_name, position) VALUES (?, ?, ?, ?, ?, ?)",
                (login, hashed_pass, full_name, role, group, position)
            )
            if success:
                messagebox.showinfo("Успех", "Пользователь добавлен")
                dialog.destroy()
                self.load_users_table()
            else:
                messagebox.showerror("Ошибка", "Не удалось добавить пользователя")

        tk.Button(dialog, text="Сохранить", bg=self.colors['success'],
                  fg='white', command=save).pack(pady=20)

    def reset_password(self):
        """Сброс пароля"""
        selected = self.users_tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите пользователя")
            return

        values = self.users_tree.item(selected[0])['values']
        user_id = values[0]

        new_pass = simpledialog.askstring("Сброс пароля", "Введите новый пароль:")
        if new_pass and len(new_pass) >= 4:
            hashed = self.auth.hash_password(new_pass)
            success = self.db.execute_query(
                "UPDATE users SET password = ? WHERE id = ?", (hashed, user_id)
            )
            if success:
                messagebox.showinfo("Успех", "Пароль изменен")
        elif new_pass:
            messagebox.showerror("Ошибка", "Пароль должен быть не менее 4 символов")

    def delete_user(self):
        """Удаление пользователя"""
        selected = self.users_tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите пользователя")
            return

        values = self.users_tree.item(selected[0])['values']
        if values[0] == self.current_user['id']:
            messagebox.showerror("Ошибка", "Нельзя удалить самого себя")
            return

        if messagebox.askyesno("Подтверждение", f"Удалить пользователя '{values[2]}'?"):
            self.db.execute_query("DELETE FROM users WHERE id = ?", (values[0],))
            self.load_users_table()

    def backup_db(self):
        """Создание резервной копии БД"""
        import shutil
        filename = filedialog.asksaveasfilename(defaultextension=".db",
                                                filetypes=[("Database files", "*.db")])
        if filename:
            shutil.copy2('technopark.db', filename)
            messagebox.showinfo("Успех", f"Резервная копия сохранена в {filename}")

    # ==================== ВСПОМОГАТЕЛЬНЫЕ МЕТОДЫ ====================

    def add_navigation_bar(self, title):
        """Добавление навигационной панели с кнопкой назад"""
        nav_frame = tk.Frame(self.root, bg=self.colors['primary'], height=50)
        nav_frame.pack(fill='x')
        nav_frame.pack_propagate(False)

        tk.Button(nav_frame, text="← Назад", bg=self.colors['secondary'],
                  fg='white', relief='flat', padx=15,
                  command=self.show_main_screen).pack(side='left', padx=15, pady=10)

        tk.Label(nav_frame, text=title, font=self.fonts['heading'],
                 fg='white', bg=self.colors['primary']).pack(side='left', padx=20)

        user_info = f"{self.current_user['full_name']} ({self.current_user['role']})"
        tk.Label(nav_frame, text=user_info, font=self.fonts['normal'],
                 fg='white', bg=self.colors['primary']).pack(side='right', padx=20)

        tk.Button(nav_frame, text="Выход", bg=self.colors['danger'],
                  fg='white', relief='flat', padx=15,
                  command=self.logout).pack(side='right', padx=10, pady=10)

    def logout(self):
        """Выход из системы"""
        self.auth.logout()
        self.show_login_screen()

    def run(self):
        """Запуск приложения"""
        self.root.mainloop()


if __name__ == "__main__":
    app = TechnoparkAppGUI()
    app.run()