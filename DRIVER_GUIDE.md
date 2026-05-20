# Инструкция по использованию `PostgresDriver`

Этот документ объясняет, как использовать модуль `postgres_driver.py` во внешних проектах.

## 1) Что делает драйвер

`PostgresDriver` — это обертка над `psycopg2`, которая дает:
- удобное подключение через `.env`;
- контекстный менеджер (`with`) с авто-`commit`/`rollback`;
- универсальные CRUD-операции;
- утилиты для работы со схемой PostgreSQL.

## 2) Установка зависимостей

В вашем проекте должны быть:
- `psycopg2-binary`
- `python-dotenv`

Установка:

```bash
pip install -r requirements.txt
```

## 3) Конфигурация `.env`

Создайте файл `.env` в корне проекта:

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=test_db
DB_USER=postgres
DB_PASSWORD=your_password
```

## 4) Базовый шаблон использования

```python
from postgres_driver import PostgresDriver

with PostgresDriver() as db:
    row = db.fetch_one("SELECT version() AS version;")
    print(row)
```

`with` автоматически:
- открывает соединение в начале;
- делает `commit`, если ошибок не было;
- делает `rollback`, если произошла ошибка;
- закрывает соединение в любом случае.

## 5) CRUD-методы

### Create
```python
new_id = db.insert(
    "users",
    {"full_name": "Alex", "email": "alex@example.com", "age": 25}
)
```

### Read
```python
all_rows = db.select("users")
filtered = db.select("users", where={"age": 25}, limit=10)
```

### Update
```python
updated = db.update("users", data={"age": 26}, where={"id": 1})
```

### Delete
```python
deleted = db.delete("users", where={"id": 1})
```

## 6) Вспомогательные методы схемы

- `table_exists(table, schema="public") -> bool`
- `list_tables(schema="public") -> list[str]`
- `get_table_columns(table, schema="public") -> list[str]`
- `create_table(create_sql)`
- `drop_table(table, schema="public", if_exists=True)`
- `truncate_table(table, schema="public", restart_identity=False)`

Пример:

```python
db.drop_table("demo_users", if_exists=True)
db.create_table(
    """
    CREATE TABLE public.demo_users (
        id SERIAL PRIMARY KEY,
        full_name VARCHAR(120) NOT NULL
    );
    """
)
print(db.table_exists("demo_users"))
print(db.get_table_columns("demo_users"))
```

## 7) Низкоуровневые методы

- `execute(query, params=None)` — для DDL/DML-запросов без возврата данных;
- `fetch_one(query, params=None)` — вернуть одну строку в виде `dict`;
- `fetch_all(query, params=None)` — вернуть список строк `list[dict]`.

## 8) Важно про транзакции

1. Если используете драйвер через `with`, обычно не нужно вручную вызывать `commit`.
2. Если используете без `with`, открывайте/закрывайте соединение сами:
   - `connect()`
   - операции
   - `commit()` или `rollback()`
   - `close()`

## 9) Типовой сценарий для внешнего проекта

1. Копируете `postgres_driver.py` в ваш проект.
2. Добавляете зависимости в ваш `requirements.txt`.
3. Создаете `.env` с параметрами БД.
4. Импортируете драйвер и работаете через `with PostgresDriver() as db:`.
5. В продакшене добавляете обработку ошибок и логирование.

## 10) Готовое демо

Полный рабочий пример CRUD + schema utils смотрите в `main.py`.
