# Подготовка PostgreSQL

Установите сервер с https://www.postgresql.org/download/ и запустите службу. Запомните имя роли и пароль, заданные при установке. pgAdmin служит клиентом, для работы нужен запущенный сервер.

В pgAdmin подключитесь к серверу, выберите базу postgres и откройте Query Tool. Один раз выполните отдельной командой от роли с правом создавать базы

    CREATE DATABASE movies_selection;

Альтернатива через терминал

    psql -h localhost -U postgres -d postgres -c "CREATE DATABASE movies_selection;"

Если база уже есть, пропустите создание. Приложение использует localhost, порт 5432, базу movies_selection и роль postgres. При другом имени роли задайте PGUSER до запуска. В macOS/Linux используйте export PGUSER=имя_роли, в PowerShell используйте $env:PGUSER="имя_роли". Точно так же меняются PGHOST, PGPORT и PGDATABASE. На macOS роль может совпадать с именем пользователя системы. Используйте роль с правами подключения и создания таблиц в выбранной базе. Пароль вводится скрыто при запуске. Поддерживаются PGPASSWORD и PGPASSFILE. Не добавляйте пароль в проект.

При первом запуске python main.py выполняет schema.sql. Для проверки откройте Query Tool именно в movies_selection и выполните

    SELECT id, title, year, genre, director, watched, rating, note
    FROM movies ORDER BY id;

    SELECT COUNT(*) AS films, COUNT(rating) AS rated, ROUND(AVG(rating), 2) AS average
    FROM movies;

Если нет подключения, проверьте службу, порт, имя базы и роль через psql -h localhost -U postgres -d movies_selection. При ошибке прав проверьте владельца базы. При ошибке импорта psycopg проверьте активное окружение и выполните python -m pip install -r requirements.txt.

## Интеграционный тест

В активном окружении после установки драйвера выполните на macOS/Linux

    RUN_PG_TESTS=1 python -m unittest -v tests.test_catalog.PostgresTests

В PowerShell

    $env:RUN_PG_TESTS="1"
    python -m unittest -v tests.test_catalog.PostgresTests
    Remove-Item Env:RUN_PG_TESTS

Тест создаёт временную таблицу movies в своём соединении. Проверяет вставку, чтение, защиту от повторов, изменение, удаление и повторный импорт. При закрытии соединения временная таблица исчезает. Требуется право TEMP на базу.
