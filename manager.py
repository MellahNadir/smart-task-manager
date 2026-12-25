from psycopg.rows import dict_row
from db import get_connection
from models import Task


class TaskManager:
    def _row_to_task(self, row: dict) -> Task:
        return Task(
            task_id=row["task_id"],
            title=row["title"],
            category=row["category"],
            priority=row["priority"],
            due_date=str(row["due_date"]),
            is_completed=row["is_completed"],
        )

    def add_task(self, title, category, priority, due_date):
        query = """
            INSERT INTO tasks_v2 (title, category, priority, due_date, is_completed)
            VALUES (%s, %s, %s, %s, FALSE)
            RETURNING task_id, title, category, priority, due_date, is_completed;
        """
        with get_connection() as conn:
            with conn.cursor(row_factory=dict_row) as cur:
                cur.execute(query, (title, category, priority, due_date))
                row = cur.fetchone()
            conn.commit()
        return self._row_to_task(row)

    def get_all_tasks(self):
        query = """
            SELECT task_id, title, category, priority, due_date, is_completed
            FROM tasks_v2
            ORDER BY task_id;
        """
        with get_connection() as conn:
            with conn.cursor(row_factory=dict_row) as cur:
                cur.execute(query)
                rows = cur.fetchall()
        return [self._row_to_task(r) for r in rows]

    def get_task_by_id(self, task_id):
        query = """
            SELECT task_id, title, category, priority, due_date, is_completed
            FROM tasks_v2
            WHERE task_id = %s;
        """
        with get_connection() as conn:
            with conn.cursor(row_factory=dict_row) as cur:
                cur.execute(query, (task_id,))
                row = cur.fetchone()
        return self._row_to_task(row) if row else None

    def update_task(
        self,
        task_id,
        title=None,
        category=None,
        priority=None,
        due_date=None,
        is_completed=None,
    ):
        fields = []
        params = []

        if title is not None:
            fields.append("title = %s")
            params.append(title)
        if category is not None:
            fields.append("category = %s")
            params.append(category)
        if priority is not None:
            fields.append("priority = %s")
            params.append(priority)
        if due_date is not None:
            fields.append("due_date = %s")
            params.append(due_date)
        if is_completed is not None:
            fields.append("is_completed = %s")
            params.append(is_completed)

        if not fields:
            return self.get_task_by_id(task_id)

        params.append(task_id)
        query = f"""
            UPDATE tasks_v2
            SET {", ".join(fields)}
            WHERE task_id = %s
            RETURNING task_id, title, category, priority, due_date, is_completed;
        """
        with get_connection() as conn:
            with conn.cursor(row_factory=dict_row) as cur:
                cur.execute(query, params)
                row = cur.fetchone()
            conn.commit()
        return self._row_to_task(row) if row else None

    def complete_task(self, task_id):
        query = """
            UPDATE tasks_v2
            SET is_completed = TRUE
            WHERE task_id = %s
            RETURNING task_id;
        """
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(query, (task_id,))
                row = cur.fetchone()
            conn.commit()
        return row is not None

    def delete_task(self, task_id):
        query = """
            DELETE FROM tasks_v2
            WHERE task_id = %s
            RETURNING task_id;
        """
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(query, (task_id,))
                row = cur.fetchone()
            conn.commit()
        return row is not None

    def filter_tasks(
        self,
        category: str | None = None,
        priority: str | None = None,
        search: str | None = None,
    ):
        conditions = []
        params = []

        if category:
            conditions.append("LOWER(category) = LOWER(%s)")
            params.append(category)
        if priority:
            conditions.append("LOWER(priority) = LOWER(%s)")
            params.append(priority)
        if search:
            conditions.append("title ILIKE %s")
            params.append(f"%{search}%")

        where_clause = f"WHERE {' AND '.join(conditions)}" if conditions else ""
        query = f"""
            SELECT task_id, title, category, priority, due_date, is_completed
            FROM tasks_v2
            {where_clause}
            ORDER BY task_id;
        """
        with get_connection() as conn:
            with conn.cursor(row_factory=dict_row) as cur:
                cur.execute(query, params)
                rows = cur.fetchall()
        return [self._row_to_task(r) for r in rows]