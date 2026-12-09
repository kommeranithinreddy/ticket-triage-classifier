import pytest
from unittest.mock import patch

from src.ticket_triage.validation import validate_ticket_input
from src.ticket_triage.classifier import ticket_classification

def test_empty_space():
    with pytest.raises(ValueError):
        validate_ticket_input('')

def test_white_space_input():
    with pytest.raises(ValueError):
        validate_ticket_input('           ')

def test_below_minimum_input():
    with pytest.raises(ValueError):
        validate_ticket_input('hi')

def test_maximum_input_exceeds():
    with pytest.raises(ValueError):
        validate_ticket_input('Nithin'*100)

def test_valid_input():
    prompt = "I'm unable to access my VDI client"
    result = validate_ticket_input(prompt)

    assert result == prompt

def test_minimum_input():
    assert validate_ticket_input("abc") == "abc"

def test_maximum_input():
    prompt = "a" * 500
    assert validate_ticket_input(prompt) == prompt

def test_input_stripping():
    result = validate_ticket_input("  My laptop is not working  ")
    assert result == "My laptop is not working"

def test_invalid_input_does_not_call_llm():
    with patch("src.ticket_triage.classifier.chat_completion") as mock_chat:
        with pytest.raises(ValueError):
            ticket_classification("")

        mock_chat.assert_not_called()
        # Verify chat_completion was never called
        
