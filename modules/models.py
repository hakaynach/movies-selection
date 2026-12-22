from dataclasses import dataclass
from typing import Optional


@dataclass
class Movie:
    title: str
    year: int
    genre: str
    director: str
    watched: bool = False
    rating: Optional[int] = None
    note: str = ""

    def __post_init__(self):
        for key in ("title", "genre", "director", "note"):
            value = getattr(self, key)
            if not isinstance(value, str) or "\x00" in value:
                raise ValueError("Ожидается текст без нулевых символов.")
            setattr(self, key, value.strip())
        if not all((self.title, self.genre, self.director)):
            raise ValueError("Заполните название, жанр и режиссёра.")
        if type(self.year) is not int or not 1888 <= self.year <= 2100:
            raise ValueError("Укажите год от 1888 до 2100.")
        if type(self.watched) is not bool:
            raise ValueError("Для watched допустимы только true и false.")
        if self.rating is not None:
            if not self.watched:
                raise ValueError("Сначала отметьте фильм как просмотренный.")
            if type(self.rating) is not int or not 1 <= self.rating <= 10:
                raise ValueError("Оценка должна быть целым числом от 1 до 10.")
        if len(self.note) > 300:
            raise ValueError("Заметка ограничена 300 символами.")
