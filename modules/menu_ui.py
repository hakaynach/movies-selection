from datetime import datetime
from pathlib import Path

from .file_manager import export_movies, read_movies
from .models import Movie
from .service import Catalog

ROOT = Path(__file__).resolve().parents[1]


def number(value, low=1, high=2147483647):
    if not value.isdecimal() or len(value) > 10 or not low <= int(value) <= high:
        raise ValueError(f"Введите целое число от {low} до {high}.")
    return int(value)


def show(rows):
    if not rows:
        print("Фильмы не найдены.")
    for i, movie in rows:
        status = "просмотрен" if movie.watched else "в планах"
        print(f"#{i}  {movie.title} ({movie.year}) · {movie.genre} · {movie.director}")
        print(f"    {status} · Оценка: {movie.rating or 'нет'} · {movie.note}")


def form(old=None):
    def field(label, default=""):
        hint = f" [{default}]" if default else ""
        return input(label + hint + ": ").strip() or default

    if old:
        print("Enter сохраняет значение в скобках. Минус очищает оценку или заметку.")
    title = field("Название", old.title if old else "")
    year = number(field("Год", str(old.year) if old else ""), 1888, 2100)
    genre = field("Жанр", old.genre if old else "")
    director = field("Режиссёр", old.director if old else "")
    status = field("1 в планах, 2 просмотрен", "2" if old and old.watched else "1")
    watched = number(status, 1, 2) == 2
    rating = None
    if watched:
        score = field("Оценка 1–10 или Enter", str(old.rating) if old and old.rating else "")
        if score and score != "-":
            rating = number(score, 1, 10)
    elif old and old.rating:
        print("При возврате в планы оценка будет снята.")
    note = field("Заметка", old.note if old else "")
    return Movie(title, year, genre, director, watched, rating, "" if note == "-" else note)


def filters(catalog):
    print("Чтобы пропустить условие, нажмите Enter.")
    title = input("Часть названия: ").strip()
    genre = input("Жанр: ").strip()
    year = input("Год: ").strip()
    score = input("Минимальная оценка: ").strip()
    status = input("1 в планах, 2 просмотрен: ").strip()
    show(catalog.select(title, genre, number(year, 1888, 2100) if year else None,
                        number(score, 1, 10) if score else None,
                        number(status, 1, 2) == 2 if status else None))


def run(db):
    catalog = Catalog(db)
    while True:
        print("\n1 Каталог   2 Добавить   3 Изменить / оценить   4 Удалить")
        print("5 Поиск и подборки   6 Статистика   7 Импорт JSON   8 Экспорт JSON   0 Выход")
        choice = input("Выбор: ").strip()
        try:
            if choice == "0":
                return
            if choice == "1":
                show(db.all())
            elif choice == "2":
                key = db.add(form())
                print(f"Добавлен фильм #{key}." if key else "Такой фильм уже есть.")
            elif choice in ("3", "4"):
                key = number(input("ID фильма: ").strip())
                old = db.get(key)
                show([(key, old)])
                if choice == "3":
                    movie = form(old)
                    if input("Сохранить изменения? (да/нет): ").strip().lower() == "да":
                        db.update(key, movie)
                        print("Изменения сохранены.")
                elif input("Удалить фильм? (да/нет): ").strip().lower() == "да":
                    db.delete(key)
                    print("Фильм удалён.")
            elif choice == "5":
                filters(catalog)
            elif choice == "6":
                total, average, genres = catalog.stats()
                print("Всего фильмов:", total)
                print("Средняя оценка:", "нет оценок" if average is None else f"{average:.2f}")
                for genre, count in genres.most_common():
                    print(f"{genre}: {count}")
            elif choice == "7":
                path = input("Файл [data/movies.json]: ").strip() or "data/movies.json"
                movies = read_movies(ROOT / path)
                added = db.import_movies(movies)
                print(f"Добавлено: {added}. Пропущено повторов: {len(movies) - added}.")
            elif choice == "8":
                path = ROOT / "reports" / datetime.now().strftime("movies_%Y%m%d_%H%M%S_%f.json")
                export_movies(path, db.all())
                print("Файл сохранён:", path)
            else:
                print("Выберите пункт от 0 до 8.")
        except FileNotFoundError:
            print("Файл не найден. Проверьте путь.")
        except (ValueError, LookupError, OSError) as error:
            print("Ошибка:", error)
