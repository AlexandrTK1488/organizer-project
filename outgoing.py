from datetime import datetime


class OutgoingManager:
    """Класс для учета выдачи материалов"""

    def __init__(self, db, auth):
        self.db = db
        self.auth = auth

    def get_all_users(self):
        """Получение списка пользователей"""
        query = "SELECT id, full_name, role FROM users ORDER BY full_name"
        return self.db.fetch_all(query)

    def get_materials_with_stock(self):
        """Получение материалов с остатками"""
        query = """
            SELECT m.id, m.name, m.unit, COALESCE(s.quantity, 0) as quantity
            FROM materials m
            LEFT JOIN stocks s ON m.id = s.material_id
            WHERE COALESCE(s.quantity, 0) > 0
            ORDER BY m.name
        """
        return self.db.fetch_all(query)

    def check_availability(self, material_id, requested_quantity):
        """Проверка наличия материала в нужном количестве"""
        query = "SELECT quantity FROM stocks WHERE material_id = ?"
        result = self.db.fetch_all(query, (material_id,))
        if result:
            available = result[0][0]
            return available >= requested_quantity, available
        return False, 0

    def create_outgoing_doc(self, user_id, responsible_id, items, return_date=None):
        """
        Создание документа выдачи
        items: список кортежей (material_id, quantity)
        """
        doc_date = datetime.now().strftime("%Y-%m-%d")

        # Создаем документ
        query = """
            INSERT INTO outgoing_docs (doc_date, user_id, responsible_id, return_date)
            VALUES (?, ?, ?, ?)
        """
        if self.db.execute_query(query, (doc_date, user_id, responsible_id, return_date)):
            doc_id = self.db.cursor.lastrowid

            # Добавляем позиции и обновляем остатки
            for material_id, quantity in items:
                # Проверяем наличие
                available, current = self.check_availability(material_id, quantity)
                if not available:
                    return False, f"Недостаточно материала ID:{material_id}. Доступно: {current}"

                # Добавляем позицию
                self.db.execute_query("""
                    INSERT INTO outgoing_items (doc_id, material_id, quantity)
                    VALUES (?, ?, ?)
                """, (doc_id, material_id, quantity))

                # Обновляем остатки
                self.db.execute_query("""
                    UPDATE stocks 
                    SET quantity = quantity - ? 
                    WHERE material_id = ?
                """, (quantity, material_id))

            # Логируем операцию
            if self.auth.current_user:
                self.db.execute_query("""
                    INSERT INTO operations_log (operation_date, user_id, operation_type, description)
                    VALUES (?, ?, ?, ?)
                """, (
                    datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    self.auth.current_user['id'],
                    "outgoing",
                    f"Выдача материалов пользователю ID:{user_id}, документ №{doc_id}"
                ))

            return True, doc_id
        return False, None

    def get_outgoing_docs(self):
        """Получение списка документов выдачи"""
        query = """
            SELECT od.id, od.doc_date, u.full_name as user, 
                   COALESCE(od.return_date, '') as return_date
            FROM outgoing_docs od
            JOIN users u ON od.user_id = u.id
            ORDER BY od.doc_date DESC
        """
        return self.db.fetch_all(query)

    def get_outgoing_items(self, doc_id):
        """Получение позиций документа выдачи"""
        query = """
            SELECT oi.id, oi.material_id, m.name, oi.quantity
            FROM outgoing_items oi
            JOIN materials m ON oi.material_id = m.id
            WHERE oi.doc_id = ?
        """
        return self.db.fetch_all(query, (doc_id,))