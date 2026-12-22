from collections import Counter
from statistics import mean


class Catalog:
    def __init__(self, db):
        self.db = db

    def select(self, title="", genre="", year=None, minimum=None, watched=None):
        """Все указанные условия действуют одновременно."""
        return [(i, m) for i, m in self.db.all()
                if title.casefold() in m.title.casefold()
                and genre.casefold() in m.genre.casefold()
                and year in (None, m.year)
                and watched in (None, m.watched)
                and (minimum is None or
                     (m.rating is not None and m.rating >= minimum))]

    def stats(self):
        movies = [m for _, m in self.db.all()]
        scores = [m.rating for m in movies if m.rating is not None]
        genres = Counter(m.genre.casefold() for m in movies)
        return len(movies), mean(scores) if scores else None, genres
