import sqlite3
from pathlib import Path

from domain.word import Word
from domain.repository import WordRepository


class SQLiteWordRepository(WordRepository):
    def __init__(self, database_path: str = "english_tutor.db"):
        self.database_path = database_path
        self._create_tables()

    def _connect(self):
        return sqlite3.connect(self.database_path)

    def _create_tables(self):
        with self._connect() as connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS words (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    english TEXT NOT NULL,
                    translation TEXT NOT NULL,
                    transcription TEXT,
                    example TEXT,
                    pronunciation_url TEXT,
                    UNIQUE(user_id, english)
                )
            """)
            connection.execute("""
                CREATE TABLE IF NOT EXISTS settings (
                    user_id INTEGER PRIMARY KEY,
                    daily_goal INTEGER NOT NULL DEFAULT 5
                )
            """)

    def add(self, user_id: int, word: Word) -> None:
        with self._connect() as connection:
            connection.execute("""
                INSERT INTO words
                (user_id, english, translation, transcription, example, pronunciation_url)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(user_id, english) DO UPDATE SET
                    translation=excluded.translation,
                    transcription=excluded.transcription,
                    example=excluded.example,
                    pronunciation_url=excluded.pronunciation_url
            """, (user_id, word.english, word.translation, word.transcription,
                  word.example, word.pronunciation_url))

    def get_all(self, user_id: int) -> list[Word]:
        with self._connect() as connection:
            rows = connection.execute("""
                SELECT id, english, translation, transcription, example, pronunciation_url
                FROM words WHERE user_id = ? ORDER BY english
            """, (user_id,)).fetchall()
        return [Word(*row) for row in rows]

    def remove(self, user_id: int, word_id: int) -> bool:
        with self._connect() as connection:
            cursor = connection.execute(
                "DELETE FROM words WHERE user_id = ? AND id = ?",
                (user_id, word_id)
            )
            return cursor.rowcount > 0

    def get_daily_goal(self, user_id: int) -> int:
        with self._connect() as connection:
            connection.execute(
                "INSERT OR IGNORE INTO settings(user_id) VALUES (?)", (user_id,)
            )
            row = connection.execute(
                "SELECT daily_goal FROM settings WHERE user_id = ?", (user_id,)
            ).fetchone()
        return row[0]

    def set_daily_goal(self, user_id: int, goal: int) -> None:
        if not 1 <= goal <= 50:
            raise ValueError("Цель должна быть от 1 до 50 слов.")
        with self._connect() as connection:
            connection.execute("""
                INSERT INTO settings(user_id, daily_goal) VALUES (?, ?)
                ON CONFLICT(user_id) DO UPDATE SET daily_goal=excluded.daily_goal
            """, (user_id, goal))
