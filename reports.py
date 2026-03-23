from datetime import datetime


class ReportsManager:
    """Класс для формирования отчетов"""

    def __init__(self, db):
        self.db = db

    def get_stock_report(self):
        """Отчет об остатках материалов"""
        query = """
            SELECT m.id, m.name, m.category, m.unit, 
                   COALESCE(s.quantity, 0) as quantity,
                   m.min_stock, m.location,
                   CASE 
                       WHEN COALESCE(s.quantity, 0) <= m.min_stock THEN 'Требуется закупка'
                       WHEN COALESCE(s.quantity, 0) = 0 THEN 'Отсутствует'
                       ELSE 'В наличии'
                   END as status
            FROM materials m
            LEFT JOIN stocks s ON m.id = s.material_id
            ORDER BY 
                CASE 
                    WHEN COALESCE(s.quantity, 0) <= m.min_stock THEN 0
                    ELSE 1
                END,
                m.name
        """
        return self.db.fetch_all(query)

    def get_movement_report(self, start_date, end_date):
        """Отчет о движении материалов за период"""
        # Поступление
        incoming_query = """
            SELECT ii.material_id, m.name, SUM(ii.quantity) as total_incoming
            FROM incoming_items ii
            JOIN incoming_docs id ON ii.doc_id = id.id
            JOIN materials m ON ii.material_id = m.id
            WHERE id.doc_date BETWEEN ? AND ?
            GROUP BY ii.material_id, m.name
        """
        incoming = self.db.fetch_all(incoming_query, (start_date, end_date))

        # Выдача
        outgoing_query = """
            SELECT oi.material_id, m.name, SUM(oi.quantity) as total_outgoing
            FROM outgoing_items oi
            JOIN outgoing_docs od ON oi.doc_id = od.id
            JOIN materials m ON oi.material_id = m.id
            WHERE od.doc_date BETWEEN ? AND ?
            GROUP BY oi.material_id, m.name
        """
        outgoing = self.db.fetch_all(outgoing_query, (start_date, end_date))

        return {
            'incoming': incoming,
            'outgoing': outgoing
        }

    def get_debt_report(self):
        """Отчет о задолженностях (невозвращенных материалах)"""
        query = """
            SELECT od.id, od.doc_date, u.full_name as user,
                   m.name as material, oi.quantity,
                   od.return_date
            FROM outgoing_docs od
            JOIN users u ON od.user_id = u.id
            JOIN outgoing_items oi ON od.id = oi.doc_id
            JOIN materials m ON oi.material_id = m.id
            WHERE od.return_date IS NOT NULL 
              AND od.return_date < date('now')
        """
        return self.db.fetch_all(query)

    def get_requests_report(self, start_date, end_date):
        """Отчет о заявках за период"""
        query = """
            SELECT r.id, r.request_date, u.full_name, 
                   r.purpose, r.status
            FROM requests r
            JOIN users u ON r.user_id = u.id
            WHERE r.request_date BETWEEN ? AND ?
            ORDER BY r.request_date DESC
        """
        return self.db.fetch_all(query, (start_date, end_date))

    def export_to_csv(self, data, filename):
        """Экспорт отчета в CSV файл"""
        import csv
        try:
            with open(filename, 'w', newline='', encoding='utf-8') as file:
                writer = csv.writer(file, delimiter=';')
                for row in data:
                    writer.writerow(row)
            return True, f"Отчет сохранен в {filename}"
        except Exception as e:
            return False, f"Ошибка сохранения: {e}"