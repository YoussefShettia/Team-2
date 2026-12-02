# Team 2 - Restaurant Ordering API

ITSC-3155 final project: a FastAPI + MySQL back end for an online restaurant ordering system (orders, menu, ingredients, payments, promo codes, reviews and staff reports).

## 1. Install
Requires Python 3.12+ and MySQL Server.

```
python -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt
```

## 2. Set up the database
1. In `api/dependencies/config.py`, set `db_password` to your MySQL root password.
2. In MySQL Workbench, create the database:
   ```sql
   CREATE DATABASE sandwich_maker_api;
   ```
3. (Optional) Load sample data (users, menu items, orders, promo codes, reviews):
   ```
   .venv/Scripts/python.exe -m api.seed
   ```

## 3. Run the server
```
.venv/Scripts/python.exe -m uvicorn api.main:app --reload
```

## 4. Try the API
Interactive docs for every endpoint: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

## 5. Run the unit tests
```
.venv/Scripts/python.exe -m pytest -q
```
The tests use mocks, so they do not need MySQL running.