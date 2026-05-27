# Docker для проекта Алгоритмика (frontend + backend + SQL Server)

## Что развернётся
- `frontend`: сборка React (Vite) + `nginx`, который раздаёт `dist` и проксирует:
  - `/api/*` на backend
  - `/media/*` на backend
- `backend`: Django REST API, запускается командой `runserver`
- `db`: контейнер MS SQL Server

## Запуск
1. Установите Docker Desktop.
2. В корне проекта создайте файл `.env` (рядом с `docker-compose.yml`) или задайте переменные в среде:

```env
MSSQL_SA_PASSWORD=ChangeMeStrongPassword!
MSSQL_DB_NAME=Algoritmica
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=*
```

3. Собрать и запустить:

```bash
docker compose up --build
```

4. Открыть в браузере:
- `http://localhost:8080`

## Важно про SQL схему
В репозитории есть SQL скрипты (`Database_schema.sql`, `database/migrations/*.sql`), но сам Django-модуль не использует Django migrations.
Поэтому после первого запуска MS SQL Server вам нужно подготовить схему БД:
- либо импортировать `Database_schema.sql` на вашу MSSQL
- либо применить `database/migrations/*.sql` поверх существующей схемы

Для перевода паролей в одну колонку `password` (хеш + подпись для админки) выполните `database/migrations/consolidate_password_column.sql` или в контейнере backend:

```bash
python manage.py consolidate_passwords
```

Docker это не выполняет автоматически, потому что в `Database_schema.sql` зашиты Windows-пути к файлам данных (`C:\Program Files\...`), которые не совпадают с окружением контейнера.

## Локальные заметки
- `backend` монтирует `./backend/media` в контейнер, поэтому загруженные файлы сохраняются на диске.

