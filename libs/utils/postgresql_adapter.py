import psycopg2
from psycopg2.extras import RealDictCursor
from psycopg2 import sql
import datetime
import json
from typing import Any, Dict, List, Optional, Tuple

class PostgresAdapter:
    def __init__(
            self,
            host: str,
            database: str,
            user: str,
            password: str,
            table_name: str,
            port: int = 5432
        ):
        self.conn = psycopg2.connect(
            host=host,
            database=database,
            user=user,
            password=password,
            port=port
        )
        self.table_name = table_name

    def create(self, data: Dict[str, Any]) -> Any:
        data["createdat"] = datetime.datetime.now()
        data["updatedat"] = datetime.datetime.now()
        columns = list(data.keys())
        values = list(data.values())
        placeholders = ', '.join(['%s'] * len(values))
        column_names = ', '.join(columns)
        query = f"INSERT INTO {self.table_name} ({column_names}) VALUES ({placeholders}) RETURNING id"
        cursor = self.conn.cursor()
        cursor.execute(query, values)
        self.conn.commit()
        inserted_id = cursor.fetchone()[0]
        cursor.close()
        return inserted_id

    def create_many(self, data_list: List[Dict[str, Any]]) -> List[Any]:
        now = datetime.datetime.now()
        inserted_ids = []
        cursor = self.conn.cursor()
        for data in data_list:
            data["createdat"] = now
            data["updatedat"] = now
            columns = list(data.keys())
            values = list(data.values())
            placeholders = ', '.join(['%s'] * len(values))
            column_names = ', '.join(columns)
            query = f"INSERT INTO {self.table_name} ({column_names}) VALUES ({placeholders}) RETURNING id"
            cursor.execute(query, values)
            inserted_ids.append(cursor.fetchone()[0])
        self.conn.commit()
        cursor.close()
        return inserted_ids

    def fetch(
        self,
        _filter: Dict[str, Any] = {},
        projection: Optional[List[str]] = None,
        exclude: bool = True,
        skip: int = 0,
        limit: int = 0,
        sort: List[Tuple[str, str]] = [("createdat", "DESC")],
        **kwargs
    ) -> List[Dict[str, Any]]:
        cursor = self.conn.cursor(cursor_factory=RealDictCursor)
        
        if projection:
            if exclude:
                query = f"SELECT * FROM {self.table_name}"
            else:
                columns = ', '.join(projection)
                query = f"SELECT {columns} FROM {self.table_name}"
        else:
            query = f"SELECT * FROM {self.table_name}"
        
        conditions = []
        values = []
        if _filter:
            for key, value in _filter.items():
                conditions.append(f"{key} = %s")
                values.append(value)
            query += " WHERE " + " AND ".join(conditions)
        
        if sort:
            order_clauses = [f"{col} {direction}" for col, direction in sort]
            query += " ORDER BY " + ", ".join(order_clauses)
        
        if limit > 0:
            query += f" LIMIT {limit}"
        
        if skip > 0:
            query += f" OFFSET {skip}"
        
        cursor.execute(query, values)
        results = cursor.fetchall()
        cursor.close()
        return [dict(row) for row in results]

    def fetch_one(
        self,
        _filter: Dict[str, Any] = {},
        projection: Optional[List[str]] = None,
        exclude: bool = True,
        **kwargs
    ) -> Optional[Dict[str, Any]]:
        cursor = self.conn.cursor(cursor_factory=RealDictCursor)
        
        if projection:
            if exclude:
                query = f"SELECT * FROM {self.table_name}"
            else:
                columns = ', '.join(projection)
                query = f"SELECT {columns} FROM {self.table_name}"
        else:
            query = f"SELECT * FROM {self.table_name}"
        
        conditions = []
        values = []
        if _filter:
            for key, value in _filter.items():
                conditions.append(f"{key} = %s")
                values.append(value)
            query += " WHERE " + " AND ".join(conditions)
        
        query += " LIMIT 1"
        
        cursor.execute(query, values)
        result = cursor.fetchone()
        cursor.close()
        return dict(result) if result else None

    def count(self, _filter: Dict[str, Any] = {}) -> int:
        cursor = self.conn.cursor()
        query = f"SELECT COUNT(*) FROM {self.table_name}"
        
        conditions = []
        values = []
        if _filter:
            for key, value in _filter.items():
                conditions.append(f"{key} = %s")
                values.append(value)
            query += " WHERE " + " AND ".join(conditions)
        
        cursor.execute(query, values)
        count = cursor.fetchone()[0]
        cursor.close()
        return count

    def update_one(self, query_filter: Dict[str, Any], _fields: Dict[str, Any] = {}) -> int:
        if not query_filter:
            raise ValueError("Query filter not set")
        _fields["updatedat"] = datetime.datetime.now()
        
        set_clauses = [f"{key} = %s" for key in _fields.keys()]
        conditions = [f"{key} = %s" for key in query_filter.keys()]
        
        query = f"UPDATE {self.table_name} SET {', '.join(set_clauses)} WHERE {' AND '.join(conditions)}"
        values = list(_fields.values()) + list(query_filter.values())
        
        cursor = self.conn.cursor()
        cursor.execute(query, values)
        self.conn.commit()
        modified = cursor.rowcount
        cursor.close()
        return modified

    def update_many(self, query_filter: Dict[str, Any], _fields: Dict[str, Any] = {}) -> int:
        if not query_filter:
            raise ValueError("Query filter not set")
        _fields["updatedat"] = datetime.datetime.now()
        
        set_clauses = [f"{key} = %s" for key in _fields.keys()]
        conditions = [f"{key} = %s" for key in query_filter.keys()]
        
        query = f"UPDATE {self.table_name} SET {', '.join(set_clauses)} WHERE {' AND '.join(conditions)}"
        values = list(_fields.values()) + list(query_filter.values())
        
        cursor = self.conn.cursor()
        cursor.execute(query, values)
        self.conn.commit()
        modified = cursor.rowcount
        cursor.close()
        return modified

    def delete_one(self, _query: Dict[str, Any] = {}) -> int:
        if not _query:
            raise ValueError("Query filter not set")
        
        conditions = [f"{key} = %s" for key in _query.keys()]
        query = f"DELETE FROM {self.table_name} WHERE {' AND '.join(conditions)} LIMIT 1"
        values = list(_query.values())
        
        cursor = self.conn.cursor()
        cursor.execute(query, values)
        self.conn.commit()
        deleted = cursor.rowcount
        cursor.close()
        return deleted

    def delete_many(self, _query: Dict[str, Any] = {}) -> int:
        if not _query:
            raise ValueError("Query filter not set")
        
        conditions = [f"{key} = %s" for key in _query.keys()]
        query = f"DELETE FROM {self.table_name} WHERE {' AND '.join(conditions)}"
        values = list(_query.values())
        
        cursor = self.conn.cursor()
        cursor.execute(query, values)
        self.conn.commit()
        deleted = cursor.rowcount
        cursor.close()
        return deleted

    def exists(self, _filter: Dict[str, Any]) -> bool:
        return self.count(_filter) > 0

    def close(self) -> None:
        self.conn.close()