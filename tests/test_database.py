import pytest
import sqlite3
from src.ticket_triage import database


@pytest.fixture
def setup_database(tmp_path, monkeypatch):
    test_db = tmp_path / "test_tickets.db"
    monkeypatch.setattr(database, "DATABASE_PATH", test_db)
    database.initialize_database()
    return test_db


def test_save_ticket(setup_database):
    ticket_id = database.save_ticket(
        description="Unable to connect to VPN",
        category="Network",
        priority="High",
        needs_human=True
    )

    assert ticket_id == 1

    ticket = database.get_ticket_by_id(ticket_id)

    assert ticket is not None
    assert ticket[0] == 1
    assert ticket[1] == "Unable to connect to VPN"
    assert ticket[2] == "Network"
    assert ticket[3] == "High"
    assert ticket[4] == 1
    assert ticket[5] is not None


def test_get_all_tickets(setup_database):
    database.save_ticket(
        description="Unable to connect to VPN",
        category="Network",
        priority="High",
        needs_human=True
    )

    database.save_ticket(
        description="Laptop screen flickering",
        category="Hardware",
        priority="Medium",
        needs_human=True
    )

    tickets = database.get_all_tickets()

    assert len(tickets) == 2
    assert tickets[0][1] == "Unable to connect to VPN"
    assert tickets[1][1] == "Laptop screen flickering"


def test_get_ticket_by_id(setup_database):
    ticket_id = database.save_ticket(
        description="Unable to connect to VPN",
        category="Network",
        priority="High",
        needs_human=True
    )

    ticket = database.get_ticket_by_id(ticket_id)

    assert ticket is not None
    assert ticket[0] == ticket_id
    assert ticket[1] == "Unable to connect to VPN"


def test_get_ticket_by_id_not_found(setup_database):
    ticket = database.get_ticket_by_id(999)

    assert ticket is None


def test_initialize_database(setup_database):

    connection = sqlite3.connect(setup_database)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'table' AND name = 'tickets'
    """)

    result = cursor.fetchone()

    connection.close()

    assert result is not None
    assert result[0] == "tickets"

    # Verify initialization can run again safely.
    database.initialize_database()

def test_update_ticket_classification(monkeypatch, tmp_path):
    import src.ticket_triage.database as database

    test_db = tmp_path / "test.db"
    monkeypatch.setattr(database, "DATABASE_PATH", test_db)

    database.initialize_database()

    ticket_id = database.save_ticket(
        "Unable to connect to VPN",
        "Network",
        "High",
        True
    )

    result = database.update_ticket_classification(
        ticket_id,
        "Network",
        "Medium",
        False
    )

    assert result is True

    ticket = database.get_ticket_by_id(ticket_id)

    assert ticket[2] == "Network"
    assert ticket[3] == "Medium"
    assert ticket[4] == 0


def test_update_nonexistent_ticket(monkeypatch, tmp_path):
    import src.ticket_triage.database as database

    test_db = tmp_path / "test.db"
    monkeypatch.setattr(database, "DATABASE_PATH", test_db)

    database.initialize_database()

    result = database.update_ticket_classification(
        999,
        "Hardware",
        "High",
        True
    )

    assert result is False


def test_update_preserves_description_and_created_at(monkeypatch, tmp_path):
    import src.ticket_triage.database as database

    test_db = tmp_path / "test.db"
    monkeypatch.setattr(database, "DATABASE_PATH", test_db)

    database.initialize_database()

    ticket_id = database.save_ticket(
        "My laptop screen is flickering",
        "Hardware",
        "Medium",
        True
    )

    original_ticket = database.get_ticket_by_id(ticket_id)

    database.update_ticket_classification(
        ticket_id,
        "Hardware",
        "Low",
        False
    )

    updated_ticket = database.get_ticket_by_id(ticket_id)

    assert updated_ticket[1] == original_ticket[1]
    assert updated_ticket[5] == original_ticket[5]