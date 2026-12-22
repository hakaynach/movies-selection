from dataclasses import astuple
from pathlib import Path

from .models import Movie


class Database:
    """Хранилище PostgreSQL. Соединение открывает main.py."""

    def __init__(self, connection):
        self.conn = connection

    def setup(self):
        path = Path(__file__).resolve().parents[1] / "schema.sql"
        self.conn.execute(path.read_text(encoding="utf-8"))

    def all(self):
        rows = self.conn.execute(
            "SELECT id, title, year, genre, director, watched, rating, note "
            "FROM movies ORDER BY id"
        )
        return [(row[0], Movie(*row[1:])) for row in rows]

    def get(self, movie_id):
        row = self.conn.execute(
            "SELECT title, year, genre, director, watched, rating, note "
            "FROM movies WHERE id = %s", (movie_id,)
        ).fetchone()
        if row is None:
            raise LookupError("Фильм с таким ID не найден.")
        return Movie(*row)

    def add(self, movie):
        row = self.conn.execute(
            "INSERT INTO movies (title, year, genre, director, watched, rating, note) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s) "
            "ON CONFLICT (title, year, director) DO NOTHING RETURNING id",
            astuple(movie)
        ).fetchone()
        return row[0] if row else None

    def update(self, movie_id, movie):
        result = self.conn.execute(
            "UPDATE movies SET title=%s, year=%s, genre=%s, director=%s, "
            "watched=%s, rating=%s, note=%s WHERE id=%s",
            (*astuple(movie), movie_id)
        )
        if not result.rowcount:
            raise LookupError("Фильм не найден.")

    def delete(self, movie_id):
        result = self.conn.execute("DELETE FROM movies WHERE id=%s", (movie_id,))
        if not result.rowcount:
            raise LookupError("Фильм не найден.")

    def import_movies(self, movies):
        with self.conn.transaction():
            return sum(self.add(m) is not None for m in movies)
