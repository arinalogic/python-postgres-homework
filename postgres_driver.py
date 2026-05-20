"""
Драйвер PostgreSQL для учебного задания: сервисный слой, связи и агрегация.

Параметры подключения загружаются из .env; операции выполняются
через параметризованные запросы, транзакции и обработку psycopg2.Error.
"""

from __future__ import annotations

import os
from typing import Any

import psycopg2
from dotenv import load_dotenv
from psycopg2.extras import RealDictCursor
from psycopg2.extensions import connection as PgConnection


class PostgresDriver:
    """Драйвер с CRUD пользователей/заказов и агрегирующими запросами."""

    def __init__(self, *, env_path: str = ".env") -> None:
        load_dotenv(env_path)
        self.connection_params: dict[str, Any] = {
            "host": os.getenv("DB_HOST", "localhost"),
            "port": os.getenv("DB_PORT", "5432"),
            "dbname": os.getenv("DB_NAME", "test_db"),
            "user": os.getenv("DB_USER", "postgres"),
            "password": os.getenv("DB_PASSWORD", ""),
        }
        self.connection: PgConnection | None = None

    def connect(self) -> None:
        if self.connection is None or self.connection.closed != 0:
            self.connection = psycopg2.connect(**self.connection_params)

    def close(self) -> None:
        if self.connection is not None and self.connection.closed == 0:
            self.connection.close()
            self.connection = None

    def create_tables(self) -> None:
        try:
            self.connect()
            with self.connection:
                with self.connection.cursor() as cursor:
                    cursor.execute(
                        """
                        CREATE TABLE public.users (
                            id SERIAL PRIMARY KEY,
                            name TEXT NOT NULL,
                            age INT CHECK (age >= 0)
                        );
                        """
                    )
                    cursor.execute(
                        """
                        CREATE TABLE public.orders (
                            id SERIAL PRIMARY KEY,
                            user_id INT REFERENCES users(id) ON DELETE CASCADE,
                            amount NUMERIC(10, 2) NOT NULL,
                            created_at TIMESTAMP DEFAULT NOW()
                        );
                        """
                    )
        except psycopg2.Error:
            raise
        finally:
            self.close()

    def add_user(self, name: str, age: int) -> int:
        try:
            self.connect()
            with self.connection:
                with self.connection.cursor() as cursor:
                    cursor.execute(
                        "INSERT INTO public.users (name, age) VALUES (%s, %s) RETURNING id;",
                        (name, age),
                    )
                    row = cursor.fetchone()
                    return int(row[0])
        except psycopg2.Error:
            raise
        finally:
            self.close()

    def add_order(self, user_id: int, amount: float) -> int:
        try:
            self.connect()
            with self.connection:
                with self.connection.cursor() as cursor:
                    cursor.execute(
                        """
                        INSERT INTO public.orders (user_id, amount)
                        VALUES (%s, %s)
                        RETURNING id;
                        """,
                        (user_id, amount),
                    )
                    row = cursor.fetchone()
                    return int(row[0])
        except psycopg2.Error:
            raise
        finally:
            self.close()

    def get_user_totals(self) -> list[dict[str, Any]]:
        try:
            self.connect()
            with self.connection:
                with self.connection.cursor(cursor_factory=RealDictCursor) as cursor:
                    cursor.execute(
                        """
                        SELECT
                            u.id,
                            u.name,
                            COALESCE(SUM(o.amount), 0.00) AS total_amount
                        FROM public.users u
                        LEFT JOIN public.orders o ON o.user_id = u.id
                        GROUP BY u.id, u.name
                        ORDER BY total_amount DESC;
                        """
                    )
                    return [dict(row) for row in cursor.fetchall()]
        except psycopg2.Error:
            raise
        finally:
            self.close()

    def delete_user(self, user_id: int) -> None:
        try:
            self.connect()
            with self.connection:
                with self.connection.cursor() as cursor:
                    cursor.execute(
                        "DELETE FROM public.users WHERE id = %s;",
                        (user_id,),
                    )
        except psycopg2.Error:
            raise
        finally:
            self.close()
