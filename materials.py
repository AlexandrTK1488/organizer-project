class MaterialsManager:
    """Класс для управления материалами"""

    def __init__(self, db):
        self.db = db

    def get_all_materials(self):
        """Получение списка всех материалов с остатками"""
        query = """
            SELECT m.id, m.name, m.category, m.unit, 
                   COALESCE(s.quantity, 0) as quantity, 
                   m.min_stock, m.location
            FROM materials m
            LEFT JOIN stocks s ON m.id = s.material_id
            ORDER BY m.name
        """
        return self.db.fetch_all(query)

    def get_material_by_id(self, material_id):
        """Получение материала по ID"""
        query = "SELECT * FROM materials WHERE id = ?"
        result = self.db.fetch_all(query, (material_id,))
        return result[0] if result else None

    def add_material(self, name, category, unit, min_stock, location):
        """Добавление нового материала"""
        query = """
            INSERT INTO materials (name, category, unit, min_stock, location)
            VALUES (?, ?, ?, ?, ?)
        """
        if self.db.execute_query(query, (name, category, unit, min_stock, location)):
            # Получаем ID нового материала
            material_id = self.db.cursor.lastrowid
            # Создаем запись об остатке
            self.db.execute_query(
                "INSERT INTO stocks (material_id, quantity) VALUES (?, 0)",
                (material_id,)
            )
            return True, "Материал успешно добавлен"
        return False, "Ошибка добавления материала"

    def update_material(self, material_id, name, category, unit, min_stock, location):
        """Обновление информации о материале"""
        query = """
            UPDATE materials 
            SET name = ?, category = ?, unit = ?, min_stock = ?, location = ?
            WHERE id = ?
        """
        if self.db.execute_query(query, (name, category, unit, min_stock, location, material_id)):
            return True, "Материал успешно обновлен"
        return False, "Ошибка обновления материала"

    def delete_material(self, material_id):
        """Удаление материала"""
        # Сначала удаляем остатки
        self.db.execute_query("DELETE FROM stocks WHERE material_id = ?", (material_id,))
        # Затем удаляем материал
        query = "DELETE FROM materials WHERE id = ?"
        if self.db.execute_query(query, (material_id,)):
            return True, "Материал успешно удален"
        return False, "Ошибка удаления материала"

    def get_materials_by_category(self, category):
        """Получение материалов по категории"""
        query = "SELECT * FROM materials WHERE category = ?"
        return self.db.fetch_all(query, (category,))

    def search_materials(self, search_text):
        """Поиск материалов по названию"""
        query = "SELECT * FROM materials WHERE name LIKE ?"
        return self.db.fetch_all(query, (f"%{search_text}%",))