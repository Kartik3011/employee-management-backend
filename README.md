# Employee Management System: Backend

Python + FastAPI + MySQL backend for the Employee Management System.

main.py is the main file. It contains the whole API (all employee endpoints, validation and database queries).

## Files

- main.py: the API
- database.py: MySQL connection
- Database.sql: creates the database and table
- tests/test_employees.py: unit tests


## Setup

1. Create and activate a virtual environment:
   `python -m venv .venv` then `.venv\Scripts\activate`
2. Install the packages: `pip install -r requirements.txt`
3. Run `Database.sql` in MySQL.
4. Start the server: `uvicorn main:app --reload`

API docs open at http://127.0.0.1:8000/docs

## Endpoints

| Method | URL | Purpose |
|---|---|---|
| POST | /employees | Create employee |
| GET | /employees | List (search, status, page, limit) |
| GET | /employees/{id} | Get one employee |
| PUT | /employees/{id} | Update employee |
| DELETE | /employees/{id} | Delete employee |

## Tests

`pytest -v`
