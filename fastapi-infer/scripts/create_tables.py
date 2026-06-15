"""Create DB tables using the project's DATABASE_URL.

Run from the project root (fastapi-infer) with the venv active:
    python scripts/create_tables.py
"""
from app.db import init_db


def main():
    init_db()
    print('Tables created')


if __name__ == '__main__':
    main()
