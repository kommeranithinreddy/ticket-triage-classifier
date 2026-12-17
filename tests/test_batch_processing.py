from unittest.mock import Mock, patch
from types import SimpleNamespace
import groq

from src.ticket_triage import main as main_module


def test_batch_continues_after_api_failure(capsys):
    valid_ticket = SimpleNamespace(
        is_valid_ticket=True,
        category="Network",
        priority="High",
        needs_human=True
    )

    with patch.object(
        main_module,
        "ticket_classification",
        side_effect=[
            valid_ticket,
            groq.APIConnectionError(request=Mock()),
            valid_ticket
        ]
    ) as mock_classifier:

        with patch.object(
            main_module,
            "save_ticket",
            side_effect=[9, 10]
        ) as mock_save:

            tickets = [
                {"record_id": 1, "description": "Unable to connect to VPN"},
                {"record_id": 2, "description": "Internet connection is down"},
                {"record_id": 3, "description": "Laptop cannot connect to Wi-Fi"}
            ]

            main_module.process_batch(tickets)

    output = capsys.readouterr().out

    assert mock_classifier.call_count == 3
    assert mock_save.call_count == 2

    assert "Record 1: Successfully saved" in output
    assert "Record 2: API connection failed" in output
    assert "Record 3: Successfully saved" in output

    assert "Successful    : 2" in output
    assert "Failed        : 1" in output

def test_batch_rejects_invalid_ticket(capsys):
    invalid_ticket = SimpleNamespace(
        is_valid_ticket=False,
        rejection_reason="No IT support request detected."
    )

    with patch.object(
        main_module,
        "ticket_classification",
        return_value=invalid_ticket
    ) as mock_classifier:

        with patch.object(
            main_module,
            "save_ticket"
        ) as mock_save:

            tickets = [
                {
                    "record_id": 1,
                    "description": "Good morning"
                }
            ]

            main_module.process_batch(tickets)

    output = capsys.readouterr().out

    assert mock_classifier.call_count == 1
    mock_save.assert_not_called()

    assert "Record 1: Rejected" in output
    assert "No IT support request detected." in output
    assert "Rejected      : 1" in output
    assert "Successful    : 0" in output
    assert "Failed        : 0" in output

def test_batch_mixed_results(capsys):
    valid_ticket = SimpleNamespace(
        is_valid_ticket=True,
        category="Network",
        priority="High",
        needs_human=True
    )

    invalid_ticket = SimpleNamespace(
        is_valid_ticket=False,
        rejection_reason="No IT support request detected."
    )

    with patch.object(
        main_module,
        "ticket_classification",
        side_effect=[
            valid_ticket,
            invalid_ticket,
            groq.APIConnectionError(request=Mock())
        ]
    ) as mock_classifier:

        with patch.object(
            main_module,
            "save_ticket",
            return_value=11
        ) as mock_save:

            tickets = [
                {"record_id": 1, "description": "Unable to connect to VPN"},
                {"record_id": 2, "description": "Good morning"},
                {"record_id": 3, "description": "Laptop cannot connect to Wi-Fi"}
            ]

            main_module.process_batch(tickets)

    output = capsys.readouterr().out

    assert mock_classifier.call_count == 3
    assert mock_save.call_count == 1

    assert "Record 1: Successfully saved" in output
    assert "Record 2: Rejected" in output
    assert "Record 3: API connection failed" in output

    assert "Total Records : 3" in output
    assert "Successful    : 1" in output
    assert "Rejected      : 1" in output
    assert "Failed        : 1" in output