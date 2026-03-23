import hashlib


class Auth:
    """Класс для авторизации пользователей"""

    def __init__(self, db):
        self.db = db
        self.current_user = None

    def hash_password(self, password):
        """Хеширование пароля"""
        return hashlib.sha256(password.encode()).hexdigest()

    def login(self, login, password):
        """Вход в систему"""
        hashed_pass = self.hash_password(password)
        query = "SELECT id, login, full_name, role FROM users WHERE login = ? AND password = ?"
        result = self.db.fetch_all(query, (login, hashed_pass))

        if result:
            self.current_user = {
                'id': result[0][0],
                'login': result[0][1],
                'full_name': result[0][2],
                'role': result[0][3]
            }
            self._log_operation("login", f"Пользователь {login} вошел в систему")
            return True, self.current_user
        else:
            return False, "Неверный логин или пароль"

    def logout(self):
        """Выход из системы"""
        if self.current_user:
            self._log_operation("logout", f"Пользователь {self.current_user['login']} вышел из системы")
            self.current_user = None
        return True

    def get_current_user(self):
        """Получение текущего пользователя"""
        return self.current_user

    def has_role(self, role):
        """Проверка роли пользователя"""
        if not self.current_user:
            return False
        return self.current_user['role'] == role

    def _log_operation(self, operation_type, description):
        """Запись операции в журнал"""
        from datetime import datetime
        query = """
            INSERT INTO operations_log (operation_date, user_id, operation_type, description)
            VALUES (?, ?, ?, ?)
        """
        self.db.execute_query(query, (
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            self.current_user['id'] if self.current_user else None,
            operation_type,
            description
        ))