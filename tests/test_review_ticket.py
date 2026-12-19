import pytest
from src.ticket_triage import main


@pytest.fixture
def mock_ticket(monkeypatch):
    ticket = (
        4,
        "Unable to connect to VPN",
        "Network",
        "High",
        1,
        "2026-12-18T10:00:00+00:00"
    )

    monkeypatch.setattr(main, "get_ticket_by_id", lambda ticket_id: ticket)
    monkeypatch.setattr(main, "display_ticket", lambda ticket: None)

    return ticket


def test_review_ticket_successful_update(monkeypatch, mock_ticket):
    inputs = iter(["TKT-0004", "3", "2", "2", "yes"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    updated_values = {}

    def mock_update(ticket_id, category, priority, needs_human):
        updated_values["values"] = (
            ticket_id, category, priority, needs_human
        )
        return True

    monkeypatch.setattr(main, "update_ticket_classification", mock_update)

    main.review_ticket()

    assert updated_values["values"] == (4, "Hardware", "Medium", False)


def test_review_ticket_keep_existing_values(monkeypatch, mock_ticket):
    inputs = iter(["TKT-0004", "", "", "", "yes"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    updated_values = {}

    def mock_update(ticket_id, category, priority, needs_human):
        updated_values["values"] = (
            ticket_id, category, priority, needs_human
        )
        return True

    monkeypatch.setattr(main, "update_ticket_classification", mock_update)

    main.review_ticket()

    assert updated_values["values"] == (4, "Network", "High", True)


def test_review_ticket_cancel_changes(monkeypatch, mock_ticket):
    inputs = iter(["TKT-0004", "3", "2", "2", "no"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    def mock_update(*args):
        pytest.fail("Database update should not be called")

    monkeypatch.setattr(main, "update_ticket_classification", mock_update)

    main.review_ticket()


def test_review_ticket_invalid_category(monkeypatch, mock_ticket):
    inputs = iter(["TKT-0004", "9"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    def mock_update(*args):
        pytest.fail("Database update should not be called")

    monkeypatch.setattr(main, "update_ticket_classification", mock_update)

    main.review_ticket()


def test_review_ticket_invalid_priority(monkeypatch, mock_ticket):
    inputs = iter(["TKT-0004", "", "9"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    def mock_update(*args):
        pytest.fail("Database update should not be called")

    monkeypatch.setattr(main, "update_ticket_classification", mock_update)

    main.review_ticket()


def test_review_ticket_invalid_needs_human(monkeypatch, mock_ticket):
    inputs = iter(["TKT-0004", "", "", "5"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    def mock_update(*args):
        pytest.fail("Database update should not be called")

    monkeypatch.setattr(main, "update_ticket_classification", mock_update)

    main.review_ticket()


def test_review_ticket_not_found(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda _: "TKT-9999")
    monkeypatch.setattr(main, "get_ticket_by_id", lambda ticket_id: None)

    def mock_update(*args):
        pytest.fail("Database update should not be called")

    monkeypatch.setattr(main, "update_ticket_classification", mock_update)

    main.review_ticket()