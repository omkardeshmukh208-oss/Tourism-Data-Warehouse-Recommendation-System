"""Reusable MySQL connection helpers for the tourism data warehouse."""

from __future__ import annotations

import os
from contextlib import contextmanager
from typing import Iterator

import mysql.connector
from mysql.connector import MySQLConnection


def get_connection(database: str | None = "tourism_dw") -> MySQLConnection:
    """Create a MySQL connection from environment variables.

    Environment variables:
    - MYSQL_HOST, default: localhost
    - MYSQL_PORT, default: 3306
    - MYSQL_USER, default: root
    - MYSQL_PASSWORD, default: empty
    - MYSQL_DATABASE, default: tourism_dw
    """
    config = {
        "host": os.getenv("MYSQL_HOST", "localhost"),
        "port": int(os.getenv("MYSQL_PORT", "3306")),
        "user": os.getenv("MYSQL_USER", "root"),
        "password": os.getenv("MYSQL_PASSWORD", ""),
    }
    selected_database = None if database is None else database or os.getenv("MYSQL_DATABASE", "tourism_dw")
    if selected_database:
        config["database"] = selected_database

    return mysql.connector.connect(**config)


@contextmanager
def mysql_cursor(database: str | None = "tourism_dw") -> Iterator[tuple[MySQLConnection, object]]:
    """Yield a connection and cursor, then commit or roll back automatically."""
    connection = get_connection(database=database)
    cursor = connection.cursor(dictionary=True)
    try:
        yield connection, cursor
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        cursor.close()
        connection.close()
