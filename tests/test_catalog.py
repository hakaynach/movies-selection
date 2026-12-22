import os
import unittest
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch

from modules.database import Database
from modules.file_manager import read_movies, export_movies
from modules.menu_ui import ROOT, form, number
from modules.models import Movie
from modules.service import Catalog


class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.movies = read_movies(ROOT / "data/movies.json")
        self.db = Mock()
        self.db.all.return_value = list(enumerate(self.movies, 1))
        self.catalog = Catalog(self.db)

    def test_stats(self):
        self.assertEqual(self.catalog.stats(), (6, 9, {"фантастика": 3, "драма": 2, "комедия": 1}))

    def test_empty(self):
        self.db.all.return_value = []
        self.assertEqual(self.catalog.stats(), (0, None, {}))

    def test_filters(self):
        self.assertEqual(self.catalog.select(genre="ФАНТАСТИКА", minimum=9), [(1, self.movies[0])])
        self.assertEqual(self.catalog.select(title="дюн", year=2021, watched=False), [(3, self.movies[2])])

    def test_bad_values(self):
        for changes in (dict(year=0), dict(title=" "), dict(rating=11), dict(watched=False),
                        dict(note="а"*301), dict(rating=True)):
            with self.assertRaises(ValueError):
                replace(self.movies[0], **changes)
        with self.assertRaises(ValueError):
            number("два")

    def test_json(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "films.json"
            with self.assertRaises(FileNotFoundError):
                read_movies(path)
            export_movies(path, self.db.all())
            self.assertEqual(read_movies(path), self.movies)
            for bad in ("[", "{}", "[{}]"):
                path.write_text(bad, encoding="utf-8")
                with self.assertRaises(ValueError):
                    read_movies(path)

    def test_watch(self):
        with patch("builtins.input", side_effect=["", "", "", "", "2", "8", "Хорошо"]):
            self.assertEqual(form(self.movies[2]), replace(self.movies[2], watched=True,
                                                          rating=8, note="Хорошо"))

    def test_missing(self):
        self.db.execute.return_value.fetchone.return_value = None
        with self.assertRaises(LookupError):
            Database(self.db).get(123)


@unittest.skipUnless(os.getenv("RUN_PG_TESTS") == "1", "Требуется PostgreSQL")
class PostgresTests(unittest.TestCase):
    def test_crud(self):
        import psycopg
        from getpass import getpass
        password = os.getenv("PGPASSWORD") or getpass("Пароль PostgreSQL: ")
        with psycopg.connect(host=os.getenv("PGHOST", "localhost"),
                             user=os.getenv("PGUSER", "postgres"),
                             dbname=os.getenv("PGDATABASE", "movies_selection"),
                             password=password, autocommit=True, connect_timeout=5) as conn:
            sql = (ROOT / "schema.sql").read_text(encoding="utf-8")
            conn.execute(sql.replace("CREATE TABLE IF NOT EXISTS", "CREATE TEMP TABLE"))
            db = Database(conn)
            film = Movie("L'été", 2020, "Драма", "Тест")
            key = db.add(film)
            self.assertEqual(db.get(key), film)
            self.assertIsNone(db.add(film))
            rated = replace(film, watched=True, rating=9)
            db.update(key, rated)
            self.assertEqual(db.all(), [(key, rated)])
            db.delete(key)
            self.assertEqual(db.all(), [])
            self.assertEqual(db.import_movies([film, film]), 1)
