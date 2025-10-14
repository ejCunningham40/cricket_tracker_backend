# FastAPI Boilerplate 🐍⚡

A FastAPI boilerplate project using SQLite for the database and Alembic for schema migrations. Includes testing setup and example routes.

---

## Table of Contents
- [SQLite Commands](#sqlite-commands)
- [Running the FastAPI App](#running-the-fastapi-app)
- [Alembic Commands](#alembic-commands)
- [Testing](#testing)

---

## SQLite Commands 🗄️


### Open sqlite shell
```shell
sqlite3 <db_name>.db
```

### Exit sqlite shell
```shell
.quit
```

### Show all tables currently in database
```shell
.schema
```

### Show all tables currently in database
```shell
.mode <option>
```
Options for mode
- `table`
- `column`
- `markdown`
- `box`

---

### Insert values
```shell
insert into <table_name> (column, headings) values (val1, val2)
```

### Get all entries from a table
```shell
select * from <table_name>
```

### Delete entries from a table
```shell
delete from <table_name> where <pk> = <id>;
```
> `pk` is what the primary key is (e.g. `id`)

---

## Running the FastAPI App 🚀
#### Start the development server with:
```shell
uvicorn app.main:app --reload
```
- Navigate to http://127.0.0.1:8000 to see your API.
- Use `/docs` for interactive API docs (Swagger UI).
- 
---

## Alembic Commands 🔧
> Important: Ensure sqlalchemy.url in alembic.ini matches the database URL in database.py.


### Create an alembic environment
```shell
alembic init alembic
```

### Create an alembic revision
```shell
alembic revision -m "<message>"
```

### Run alembic revision/upgrade
```shell
alembic upgrade <revision_id>
```
Python code for running the upgrade. Goes in the revision file.
```python
def upgrade() -> None:
    """Upgrade schema."""
    op.add_column('<table_name>', sa.Column('<column_name>', sa.String(), nullable=True))
```

### Run alembic downgrade
```shell
alembic downgrade -1
```
Python code for running the downgrade. Goes in the revision file.
```python
def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column('<table_name>', '<column_name>')
```

---

## Testing 🧪

Run all tests using pytest:
```shell
pytest
```



## DUMMY DATA
### Create User
```json
{
  "email": "admin@example.com",
  "username": "admin",
  "first_name": "Ethan",
  "last_name": "Cunningham",
  "password": "@Ej725267",
  "role": "admin",
  "phone_number": "0609760598"
}
```
### Create Training Session 
```json
{
  "notes": "Test Note",
  "bowling_length": 45,
  "technical_balls_bowled": 0,
  "target_balls_bowled": 0,
  "practice_balls_bowled": 36,
  "bowling_intensity": 7,
  "batting_length": 30,
  "batting_intensity": 4,
  "fielding_length": 0,
  "fielding_intensity": 0
}
```