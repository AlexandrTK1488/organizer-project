import sqlite3
import os


class Database:
    """Класс для работы с базой данных SQLite"""

    def __init__(self, db_name="technopark.db"):
        """Инициализация подключения к БД"""
        self.db_name = db_name
        self.connection = None
        self.cursor = None

    def connect(self):
        """Установка соединения с базой данных"""
        try:
            self.connection = sqlite3.connect(self.db_name)
            self.cursor = self.connection.cursor()
            print(f"Подключение к БД {self.db_name} успешно установлено")
            return True
        except sqlite3.Error as e:
            print(f"Ошибка подключения к БД: {e}")
            return False

    def disconnect(self):
        """Закрытие соединения с базой данных"""
        if self.connection:
            self.connection.close()
            print("Соединение с БД закрыто")

    def execute_query(self, query, params=None):
        """Выполнение SQL-запроса"""
        try:
            if params:
                self.cursor.execute(query, params)
            else:
                self.cursor.execute(query)
            self.connection.commit()
            return True
        except sqlite3.Error as e:
            print(f"Ошибка выполнения запроса: {e}")
            return False

    def fetch_all(self, query, params=None):
        """Получение всех записей из БД"""
        try:
            if params:
                self.cursor.execute(query, params)
            else:
                self.cursor.execute(query)
            return self.cursor.fetchall()
        except sqlite3.Error as e:
            print(f"Ошибка получения данных: {e}")
            return []

    def create_tables(self):
        """Создание таблиц базы данных"""
        # Таблица пользователей
        users_table = """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            login TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            full_name TEXT NOT NULL,
            role TEXT NOT NULL,
            student_id TEXT,
            group_name TEXT,
            position TEXT
        )
        """

        # Таблица материалов
        materials_table = """
        CREATE TABLE IF NOT EXISTS materials (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            unit TEXT NOT NULL,
            min_stock INTEGER DEFAULT 0,
            location TEXT
        )
        """

        # Таблица остатков
        stocks_table = """
        CREATE TABLE IF NOT EXISTS stocks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            material_id INTEGER NOT NULL,
            quantity INTEGER DEFAULT 0,
            FOREIGN KEY (material_id) REFERENCES materials(id)
        )
        """

        # Таблица поставщиков
        suppliers_table = """
        CREATE TABLE IF NOT EXISTS suppliers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            inn TEXT,
            contact_person TEXT,
            phone TEXT
        )
        """

        # Таблица документов поступления
        incoming_docs_table = """
        CREATE TABLE IF NOT EXISTS incoming_docs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            doc_number TEXT NOT NULL,
            doc_date TEXT NOT NULL,
            supplier_id INTEGER,
            FOREIGN KEY (supplier_id) REFERENCES suppliers(id)
        )
        """

        # Таблица позиций поступления
        incoming_items_table = """
        CREATE TABLE IF NOT EXISTS incoming_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            doc_id INTEGER NOT NULL,
            material_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            price REAL,
            FOREIGN KEY (doc_id) REFERENCES incoming_docs(id),
            FOREIGN KEY (material_id) REFERENCES materials(id)
        )
        """

        # Таблица заявок
        requests_table = """
        CREATE TABLE IF NOT EXISTS requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            request_date TEXT NOT NULL,
            user_id INTEGER NOT NULL,
            status TEXT DEFAULT 'pending',
            purpose TEXT,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
        """

        # Таблица позиций заявок
        request_items_table = """
        CREATE TABLE IF NOT EXISTS request_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            request_id INTEGER NOT NULL,
            material_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            FOREIGN KEY (request_id) REFERENCES requests(id),
            FOREIGN KEY (material_id) REFERENCES materials(id)
        )
        """

        # Таблица документов выдачи
        outgoing_docs_table = """
        CREATE TABLE IF NOT EXISTS outgoing_docs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            doc_date TEXT NOT NULL,
            user_id INTEGER NOT NULL,
            responsible_id INTEGER,
            return_date TEXT,
            FOREIGN KEY (user_id) REFERENCES users(id),
            FOREIGN KEY (responsible_id) REFERENCES users(id)
        )
        """

        # Таблица позиций выдачи
        outgoing_items_table = """
        CREATE TABLE IF NOT EXISTS outgoing_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            doc_id INTEGER NOT NULL,
            material_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            FOREIGN KEY (doc_id) REFERENCES outgoing_docs(id),
            FOREIGN KEY (material_id) REFERENCES materials(id)
        )
        """

        # Журнал операций
        operations_log_table = """
        CREATE TABLE IF NOT EXISTS operations_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            operation_date TEXT NOT NULL,
            user_id INTEGER NOT NULL,
            operation_type TEXT NOT NULL,
            description TEXT,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
        """

        tables = [users_table, materials_table, stocks_table, suppliers_table,
                  incoming_docs_table, incoming_items_table, requests_table,
                  request_items_table, outgoing_docs_table, outgoing_items_table,
                  operations_log_table]

        for table in tables:
            self.execute_query(table)

        print("Все таблицы успешно созданы")

    def insert_test_data(self):
        """Вставка тестовых данных"""
        # Проверяем, есть ли уже пользователи
        users = self.fetch_all("SELECT COUNT(*) FROM users")
        if users[0][0] > 0:
            print("Тестовые данные уже существуют")
            return

        # Добавляем пользователей
        users_data = [
            ("admin", "admin123", "Администратор Системы", "admin", None, None, None),
            ("kladovshik", "klad123", "Иванов Иван Иванович", "storekeeper", None, None, "Кладовщик"),
            ("rukovoditel", "ruk123", "Петров Петр Петрович", "manager", None, None, "Руководитель лаборатории"),
            ("student", "stud123", "Сидоров Алексей", "student", "СБ-001", "ИТ-41", None)
        ]

        for user in users_data:
            self.execute_query("""
                INSERT INTO users (login, password, full_name, role, student_id, group_name, position)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, user)

        # Добавляем материалы
        materials_data = [
            ("Пластик PLA (белый)", "3D-печать", "кг", 1, "Склад А, стеллаж 1"),
            ("Пластик PLA (синий)", "3D-печать", "кг", 1, "Склад А, стеллаж 1"),
            ("Arduino Uno", "Электроника", "шт", 5, "Лаб. электроники, шкаф 2"),
            ("Датчик температуры DHT22", "Электроника", "шт", 5, "Лаб. электроники, шкаф 2"),
            ("Резистор 10кОм", "Электроника", "шт", 50, "Лаб. электроники, ящик 3"),
            ("Провода (набор)", "Электроника", "шт", 10, "Лаб. электроники, ящик 1")
        ]

        for material in materials_data:
            self.execute_query("""
                INSERT INTO materials (name, category, unit, min_stock, location)
                VALUES (?, ?, ?, ?, ?)
            """, material)

        # Добавляем начальные остатки
        stocks_data = [
            (1, 5), (2, 3), (3, 8), (4, 2), (5, 12), (6, 7)
        ]

        for i, stock in enumerate(stocks_data, 1):
            self.execute_query("""
                INSERT INTO stocks (material_id, quantity)
                VALUES (?, ?)
            """, stock)

        print("Тестовые данные успешно добавлены")