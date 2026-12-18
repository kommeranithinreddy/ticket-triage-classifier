from pathlib import Path
import sqlite3
from datetime import datetime, timezone

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATABASE_PATH = PROJECT_ROOT / "data" / "tickets.db"


def initialize_database() -> None:
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DATABASE_PATH)
    try: 
        cursor = connection.cursor()
        cursor.execute(
            '''
            CREATE TABLE IF NOT EXISTS tickets(
                ticket_id INTEGER PRIMARY KEY AUTOINCREMENT,
                description TEXT NOT NULL,
                category TEXT NOT NULL,
                priority TEXT NOT NULL,
                needs_human INTEGER NOT NULL CHECK(needs_human IN (0, 1)),
                created_at TEXT NOT NULL
            );
            '''
        )
        connection.commit()
    finally:
        connection.close()

def save_ticket(
    description: str,
    category: str,
    priority: str,
    needs_human: bool
    ) -> int:

    connection = sqlite3.connect(DATABASE_PATH)
    try:
        cursor = connection.cursor()
        created_at = datetime.now(timezone.utc).isoformat()
        cursor.execute(
            '''
            INSERT INTO tickets (
                description,
                category,
                priority,
                needs_human,
                created_at
            )
            VALUES (?, ?, ?, ?, ?)
            ''',
            (description, category, priority, needs_human, created_at)
        )

        connection.commit()
        return cursor.lastrowid
    finally:
        connection.close()


def get_all_tickets() -> list[tuple] | None:
    connection = sqlite3.connect(DATABASE_PATH)
    try:
        cursor = connection.cursor()
        cursor.execute('''
                SELECT ticket_id, description, category, priority, needs_human, created_at
                FROM tickets''')
        result = cursor.fetchall()
        return result
    finally:
        connection.close()

def get_ticket_by_id(ticket_id: int) -> tuple | None:
    connection = sqlite3.connect(DATABASE_PATH)

    try:
        cursor = connection.cursor()
        cursor.execute(
            '''
            SELECT ticket_id, description, category, priority, needs_human, created_at
            FROM tickets
            WHERE ticket_id = ?
            ''',
            (ticket_id,)
        )

        result = cursor.fetchone()
        return result

    finally:
        connection.close()

def update_ticket_classification(
    ticket_id: int,
    category: str,
    priority: str,
    needs_human: bool
) -> bool:
    connection = sqlite3.connect(DATABASE_PATH)

    try:
        cursor = connection.cursor()

        cursor.execute(
            '''
            UPDATE tickets
            SET category = ?,
                priority = ?,
                needs_human = ?
            WHERE ticket_id = ?
            ''',
            (category, priority, needs_human, ticket_id)
        )

        if cursor.rowcount == 0:
            return False

        connection.commit()
        return True

    finally:
        connection.close()