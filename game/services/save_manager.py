"""Высокоуровневые операции сохранения игрового прогресса."""

from game.services.database import Database


class SaveManager:
    """Скрывает SQL-запросы от игровых состояний."""

    def __init__(self, database: Database) -> None:
        self.database = database

    @property
    def unlocked_level(self) -> int:
        with self.database.connect() as connection:
            row = connection.execute(
                "SELECT unlocked_level FROM campaign WHERE id = 1"
            ).fetchone()
        return int(row["unlocked_level"])

    def record_attempt(self, level_number: int) -> None:
        with self.database.connect() as connection:
            connection.execute(
                """INSERT INTO level_stats (level_number, attempts)
                   VALUES (?, 1)
                   ON CONFLICT(level_number) DO UPDATE SET attempts = attempts + 1""",
                (level_number,),
            )

    def record_exam(self, level_number: int, score: int, passed: bool) -> None:
        with self.database.connect() as connection:
            connection.execute(
                """INSERT INTO level_stats (level_number, best_score, passed)
                   VALUES (?, ?, ?)
                   ON CONFLICT(level_number) DO UPDATE SET
                       best_score = MAX(best_score, excluded.best_score),
                       passed = MAX(passed, excluded.passed)""",
                (level_number, score, int(passed)),
            )
            if passed:
                connection.execute(
                    "UPDATE campaign SET unlocked_level = MAX(unlocked_level, ?) WHERE id = 1",
                    (level_number + 1,),
                )

    def mark_secret_found(self, level_number: int) -> None:
        with self.database.connect() as connection:
            connection.execute(
                """INSERT INTO secrets (level_number, found) VALUES (?, 1)
                   ON CONFLICT(level_number) DO UPDATE SET found = 1""",
                (level_number,),
            )

    def is_secret_found(self, level_number: int) -> bool:
        with self.database.connect() as connection:
            row = connection.execute(
                "SELECT found FROM secrets WHERE level_number = ?",
                (level_number,),
            ).fetchone()
        return bool(row["found"]) if row else False

    def get_level_stats(self, level_number: int) -> dict[str, int]:
        with self.database.connect() as connection:
            row = connection.execute(
                "SELECT attempts, best_score, passed FROM level_stats WHERE level_number = ?",
                (level_number,),
            ).fetchone()
        if row is None:
            return {"attempts": 0, "best_score": 0, "passed": 0}
        return {key: int(row[key]) for key in ("attempts", "best_score", "passed")}

    def reset_progress(self) -> None:
        with self.database.connect() as connection:
            connection.execute("UPDATE campaign SET unlocked_level = 1 WHERE id = 1")
            connection.execute("DELETE FROM level_stats")
            connection.execute("DELETE FROM secrets")
