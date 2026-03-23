from datetime import datetime


class RequestManager:
    """Класс для управления заявками"""

    def __init__(self, db, auth):
        self.db = db
        self.auth = auth

    def create_request(self, user_id, purpose, items):
        """
        Создание заявки
        items: список кортежей (material_id, quantity)
        """
        request_date = datetime.now().strftime("%Y-%m-%d")

        query = """
            INSERT INTO requests (request_date, user_id, status, purpose)
            VALUES (?, ?, 'pending', ?)
        """
        if self.db.execute_query(query, (request_date, user_id, purpose)):
            request_id = self.db.cursor.lastrowid

            for material_id, quantity in items:
                self.db.execute_query("""
                    INSERT INTO request_items (request_id, material_id, quantity)
                    VALUES (?, ?, ?)
                """, (request_id, material_id, quantity))

            return True, request_id
        return False, None

    def get_requests_by_status(self, status):
        """Получение заявок по статусу"""
        query = """
            SELECT r.id, r.request_date, u.full_name, r.purpose, r.status
            FROM requests r
            JOIN users u ON r.user_id = u.id
            WHERE r.status = ?
            ORDER BY r.request_date DESC
        """
        return self.db.fetch_all(query, (status,))

    def get_requests_by_user(self, user_id):
        """Получение заявок пользователя"""
        query = """
            SELECT id, request_date, status, purpose
            FROM requests
            WHERE user_id = ?
            ORDER BY request_date DESC
        """
        return self.db.fetch_all(query, (user_id,))

    def get_request_items(self, request_id):
        """Получение позиций заявки"""
        query = """
            SELECT ri.id, ri.material_id, m.name, ri.quantity,
                   COALESCE(s.quantity, 0) as available
            FROM request_items ri
            JOIN materials m ON ri.material_id = m.id
            LEFT JOIN stocks s ON m.id = s.material_id
            WHERE ri.request_id = ?
        """
        return self.db.fetch_all(query, (request_id,))

    def approve_request(self, request_id):
        """Утверждение заявки"""
        query = "UPDATE requests SET status = 'approved' WHERE id = ?"
        if self.db.execute_query(query, (request_id,)):
            return True, "Заявка утверждена"
        return False, "Ошибка утверждения заявки"

    def reject_request(self, request_id, reason):
        """Отклонение заявки"""
        query = "UPDATE requests SET status = 'rejected' WHERE id = ?"
        if self.db.execute_query(query, (request_id,)):
            # Можно добавить поле reason в таблицу, если нужно
            return True, f"Заявка отклонена: {reason}"
        return False, "Ошибка отклонения заявки"