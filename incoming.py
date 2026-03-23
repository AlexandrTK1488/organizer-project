from datetime import datetime


class IncomingManager:
    """Класс для учета поступления материалов"""

    def __init__(self, db, auth):
        self.db = db
        self.auth = auth

    def get_all_suppliers(self):
        """Получение списка поставщиков"""
        query = "SELECT * FROM suppliers ORDER BY name"
        return self.db.fetch_all(query)

    def add_supplier(self, name, inn, contact_person, phone):
        """Добавление нового поставщика"""
        query = """
            INSERT INTO suppliers (name, inn, contact_person, phone)
            VALUES (?, ?, ?, ?)
        """
        if self.db.execute_query(query, (name, inn, contact_person, phone)):
            return True, "Поставщик успешно добавлен"
        return False, "Ошибка добавления поставщика"

    def create_incoming_doc(self, doc_number, supplier_id, items):
        """
        Создание документа поступления
        items: список кортежей (material_id, quantity, price)
        """
        doc_date = datetime.now().strftime("%Y-%m-%d")

        # Создаем документ
        query = """
            INSERT INTO incoming_docs (doc_number, doc_date, supplier_id)
            VALUES (?, ?, ?)
        """
        if self.db.execute_query(query, (doc_number, doc_date, supplier_id)):
            doc_id = self.db.cursor.lastrowid

            # Добавляем позиции
            for material_id, quantity, price in items:
                self.db.execute_query("""
                    INSERT INTO incoming_items (doc_id, material_id, quantity, price)
                    VALUES (?, ?, ?, ?)
                """, (doc_id, material_id, quantity, price))

                # Обновляем остатки
                self.db.execute_query("""
                    UPDATE stocks 
                    SET quantity = quantity + ? 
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
                    "incoming",
                    f"Документ поступления №{doc_number}, поставщик ID:{supplier_id}"
                ))

            return True, doc_id
        return False, None

    def get_incoming_docs(self):
        """Получение списка документов поступления"""
        query = """
            SELECT id, doc_number, doc_date, supplier_id 
            FROM incoming_docs 
            ORDER BY doc_date DESC
        """
        return self.db.fetch_all(query)

    def get_incoming_items(self, doc_id):
        """Получение позиций документа поступления"""
        query = """
            SELECT ii.id, ii.material_id, m.name, ii.quantity, ii.price
            FROM incoming_items ii
            JOIN materials m ON ii.material_id = m.id
            WHERE ii.doc_id = ?
        """
        return self.db.fetch_all(query, (doc_id,))