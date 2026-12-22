import json
from dataclasses import asdict

from .models import Movie


def read_movies(path):
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (UnicodeError, json.JSONDecodeError) as error:
        raise ValueError("Повреждён JSON или нарушена кодировка UTF-8.") from error
    if not isinstance(data, list):
        raise ValueError("Ожидается список фильмов.")
    movies = []
    for number, item in enumerate(data, 1):
        try:
            movies.append(Movie(**item))
        except (TypeError, ValueError) as error:
            raise ValueError(f"Ошибка в записи №{number}. Проверьте поля и значения.") from error
    return movies


def export_movies(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    data = [asdict(movie) for _, movie in rows]
    with path.open("x", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)
