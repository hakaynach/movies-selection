import os
from getpass import getpass

from modules.database import Database
from modules.menu_ui import run


def main():
    try:
        import psycopg
    except ImportError:
        print("Установите драйвер: python -m pip install -r requirements.txt")
        return 1

    settings = dict(host=os.getenv("PGHOST", "localhost"),
                    port=os.getenv("PGPORT", "5432"),
                    dbname=os.getenv("PGDATABASE", "movies_selection"),
                    user=os.getenv("PGUSER", "postgres"))
    if not os.getenv("PGPASSWORD") and not os.getenv("PGPASSFILE"):
        settings["password"] = getpass("Пароль PostgreSQL: ")
    try:
        with psycopg.connect(**settings, connect_timeout=5, autocommit=True) as conn:
            db = Database(conn)
            db.setup()
            while True:
                try:
                    run(db)
                    return 0
                except psycopg.errors.UniqueViolation:
                    print("Такой фильм уже есть. Изменения отменены.")
                except psycopg.Error as error:
                    if conn.closed:
                        raise
                    print("Операция отклонена PostgreSQL:", type(error).__name__)
    except psycopg.OperationalError:
        print("Нет подключения к PostgreSQL. Проверьте сервер, порт, базу, логин и пароль.")
    except psycopg.Error as error:
        print("Ошибка настройки PostgreSQL:", type(error).__name__)
    except (OSError, UnicodeError):
        print("Не удалось прочитать schema.sql.")
    return 1


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (KeyboardInterrupt, EOFError):
        print("\nРабота завершена.")
