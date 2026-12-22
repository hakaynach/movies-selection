CREATE TABLE IF NOT EXISTS movies (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    title TEXT NOT NULL CHECK (trim(title) <> ''),
    year INTEGER NOT NULL CHECK (year BETWEEN 1888 AND 2100),
    genre TEXT NOT NULL CHECK (trim(genre) <> ''),
    director TEXT NOT NULL CHECK (trim(director) <> ''),
    watched BOOLEAN NOT NULL DEFAULT FALSE,
    rating INTEGER CHECK (rating BETWEEN 1 AND 10),
    note VARCHAR(300) NOT NULL DEFAULT '',
    CHECK (watched OR rating IS NULL),
    UNIQUE (title, year, director)
);
