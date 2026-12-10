"""Низкоуровневое хранилище игрового прогресса SQLite."""

from pathlib import Path
import sqlite3


class Database:
    """Отвечает только за подключение и создание схемы базы данных."""

    def __init__(self, database_path: str | Path) -> None:
        self.path = Path(database_path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.path)
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize(self) -> None:
        with self.connect() as connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS campaign (
                    id INTEGER PRIMARY KEY CHECK (id = 1),
                    unlocked_level INTEGER NOT NULL DEFAULT 1
                )
            """)
            connection.execute("""
                INSERT OR IGNORE INTO campaign (id, unlocked_level) VALUES (1, 1)
            """)
            connection.execute("""
                CREATE TABLE IF NOT EXISTS level_stats (
                    level_number INTEGER PRIMARY KEY,
                    attempts INTEGER NOT NULL DEFAULT 0,
                    best_score INTEGER NOT NULL DEFAULT 0,
                    passed INTEGER NOT NULL DEFAULT 0
                )
            """)
            connection.execute("""
                CREATE TABLE IF NOT EXISTS secrets (
                    level_number INTEGER PRIMARY KEY,
                    found INTEGER NOT NULL DEFAULT 0
                )
            """)
