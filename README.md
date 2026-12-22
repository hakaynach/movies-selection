# Каталог фильмов и система личных оценок

Индивидуальный проект № 5, третий семестр. 

Консольный инструмент хранит личную коллекцию в PostgreSQL. В ней можно вести список планов, отмечать просмотр, ставить оценки от 1 до 10 и оставлять заметки до 300 символов без
сторонних NLP-библиотек.

## Команда и роли
Измайлова П. - Тимлид, аналитик, UI/Тестировщик. 

Я выполняла проект индивидуально. В feature/catalog я разделила данные фильма и операции над коллекцией. Movie в modules/models.py проверяет название, год, жанр, режиссёра, статус, оценку и заметку. Catalog в modules/service.py получает объект Database и вызывает all() для подбора и статистики. Для небольшой личной коллекции фильтры выполняются в Python.

В feature/storage я реализовала Database в modules/database.py с методами get, all, add, update, delete и import_movies. Модуль file_manager.py отвечает за JSON. В feature/menu я связала меню с хранилищем. main.py открывает и закрывает соединение. В feature/tests я добавила проверки. Все ветки сохранены после слияния в main.


## Как запустить проект

Установите Python 3.10–3.13 и PostgreSQL. По [инструкции](POSTGRESQL.md) создайте базу movies_selection. Откройте терминал в каталоге с main.py. Виртуальное окружение создаётся на каждом компьютере заново.

macOS или Linux

    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt
    python main.py

Windows 

    py -m venv .venv
    .venv\Scripts\Activate.ps1
    python -m pip install -r requirements.txt
    python main.py

Если PowerShell блокирует активацию, используйте .venv\Scripts\python.exe вместо python в последних двух командах. При запуске введите пароль роли PostgreSQL. Символы пароля не отображаются.

## Технологии и модули
- Python 3.10+
- Стандартные модули: string, collections, datetime
- Без сторонних NLP-библиотек

## Структура репозитория

```text
movies-selection/
├── main.py                 # Точка входа в приложение
├── schema.sql              # SQL-схема базы данных PostgreSQL
├── requirements.txt        # Зависимости проекта
├── .gitignore              # Файлы и директории, исключённые из Git
├── README.md               # Описание проекта и инструкция по запуску
├── POSTGRESQL.md           # Инструкция по настройке PostgreSQL
├── DEFENSE.md              # Сценарий демонстрации проекта
│
├── modules/                # Основные модули приложения
│   ├── __init__.py         # Инициализация пакета
│   ├── models.py           # Класс Movie и проверка данных фильма
│   ├── database.py         # Класс Database и SQL-запросы
│   ├── service.py          # Класс Catalog, поиск и статистика
│   ├── file_manager.py     # Импорт и экспорт данных в формате JSON
│   └── menu_ui.py          # Консольное меню и обработка ввода
│
├── data/                   # Исходные данные
│   └── movies.json         # Тестовая коллекция фильмов
│
├── reports/                # Экспортированные данные
│   └── .gitkeep            # Сохранение пустой директории в Git
│
└── tests/                  # Автоматические тесты
    ├── __init__.py         # Инициализация пакета тестов
    └── test_catalog.py     # Модульные и интеграционные тесты
```
