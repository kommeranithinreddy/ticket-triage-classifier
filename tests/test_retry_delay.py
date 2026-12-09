import groq

from pydantic import ValidationError
from json import JSONDecodeError
from unittest.mock import Mock, patch
from src.ticket_triage.classifier import get_retry_delay, TicketClassification
import src.ticket_triage.main as main_module


def create_rate_limit_error(retry_after=None):
    error = Mock(spec=groq.RateLimitError)
    error.response = Mock()
    error.response.headers.get.return_value = retry_after
    return error

def test_valid_retry_delay():
    error = create_rate_limit_error(15)

    assert get_retry_delay(error) == 15

def test_missing_retry_error():
    error = create_rate_limit_error(None)

    assert get_retry_delay(error) == None

def test_invalid_retry_delay():
    error = create_rate_limit_error("abc")

    assert get_retry_delay(error) == None


def test_rate_limit_fallback():
    with patch.object(
        main_module, 
        "ticket_classification",
        side_effect = groq.RateLimitError(
            "Rate Limit Exceeded",
            response = Mock(status_code = 429, request = Mock()),
            body=None
        )):
        with patch.object(main_module, "get_retry_delay", return_value = None):
            with patch.object(main_module, "wait_for_retry") as mock_wait:
                with patch("builtins.input", side_effect = ["1", "Test ticket", "2"]):
                    main_module.main()


                mock_wait.assert_called_once_with(30)

def test_rate_limit_with_retry_delay():
    with patch.object(
        main_module, 
        "ticket_classification",
        side_effect = groq.RateLimitError(
            "Rate Limit Exceeded",
            response = Mock(status_code = 429, request = Mock()),
            body=None
        )):
        with patch.object(main_module, "get_retry_delay", return_value = 15):
            with patch.object(main_module, "wait_for_retry") as mock_wait:
                with patch("builtins.input", side_effect = ["1", "Test ticket", "2"]):
                    main_module.main()


                mock_wait.assert_called_once_with(15)


def test_rate_limit_with_retry_delay(capsys):
    with patch.object(
        main_module, 
        "ticket_classification",
        side_effect = groq.APIConnectionError(
            request = Mock()                 
        )):
        with patch("builtins.input", side_effect = ["1", "Test ticket", "2"]):
            main_module.main()
            captured = capsys.readouterr()
        assert "Unable to connect to the Groq API" in captured.out
        assert "Please check your internet connection and try again" in captured.out


def test_api_status_error(capsys):
    with patch.object(
        main_module, 
        "ticket_classification",
        side_effect = groq.APIStatusError(
            "Internal Server Error",
            response = Mock(status_code = 500, request = Mock()),
            body = None                 
        )):
        with patch("builtins.input", side_effect = ["1", "Test ticket", "2"]):
            main_module.main()
            captured = capsys.readouterr()
        assert "API Error (500): Internal Server Error" in captured.out

def test_api_authentication(capsys):
    with patch.object(
        main_module, 
        "ticket_classification",
        side_effect = groq.AuthenticationError(
            "API Authentication Error",
            response = Mock(status_code = 401, request = Mock()),
            body = None                 
        )):
        with patch("builtins.input", side_effect = ["1", "Test ticket", "2"]):
            main_module.main()
            captured = capsys.readouterr()
        assert "Authentication Failed" in captured.out
        assert "Please check your Groq API key configuration" in captured.out

def test_permission_denied(capsys):
    with patch.object(
        main_module, 
        "ticket_classification",
        side_effect = groq.PermissionDeniedError(
            "Permission Denied Error",
            response = Mock(status_code = 403, request = Mock()),
            body = None                 
        )):
        with patch("builtins.input", side_effect = ["1", "Test ticket", "2"]):
            main_module.main()
            captured = capsys.readouterr()
        assert "Permission Denied Error (403): Permission Denied Error" in captured.out

def test_internal_server_error(capsys):
    with patch.object(
        main_module, 
        "ticket_classification",
        side_effect = groq.InternalServerError(
            "Internal Server Error",
            response = Mock(status_code = 500, request = Mock()),
            body = None                 
        )):
        with patch("builtins.input", side_effect = ["1", "Test ticket", "2"]):
            main_module.main()
            captured = capsys.readouterr()
        assert "Groq Server is temporarily unavailable" in captured.out
        assert "Please try again later" in captured.out


def test_bad_request_error(capsys):
    with patch.object(
        main_module, 
        "ticket_classification",
        side_effect = groq.BadRequestError(
            "Bad Request Error",
            response = Mock(status_code = 400, request = Mock()),
            body = None                 
        )):
        with patch("builtins.input", side_effect = ["1", "Test ticket", "2"]):
            main_module.main()
            captured = capsys.readouterr()
        assert "Invalid API request" in captured.out
        assert "Please check the request configuration" in captured.out

def test_resource_not_found_error(capsys):
    with patch.object(
        main_module, 
        "ticket_classification",
        side_effect = groq.NotFoundError(
            "Resource Not Found Error",
            response = Mock(status_code = 404, request = Mock()),
            body = None                 
        )):
        with patch("builtins.input", side_effect = ["1", "Test ticket", "2"]):
            main_module.main()
            captured = capsys.readouterr()
        assert "Request resource Not Found" in captured.out
        assert "Please check and try again" in captured.out

def test_unprocessable_entity_error(capsys):
    with patch.object(
        main_module, 
        "ticket_classification",
        side_effect = groq.UnprocessableEntityError(
            "Resource Not Found Error",
            response = Mock(status_code = 422, request = Mock()),
            body = None                 
        )):
        with patch("builtins.input", side_effect = ["1", "Test ticket", "2"]):
            main_module.main()
            captured = capsys.readouterr()
        assert "Request cannot be processed" in captured.out
        assert "Please check and try again" in captured.out


def test_api_timeout_error(capsys):
    with patch.object(
        main_module, 
        "ticket_classification",
        side_effect = groq.APITimeoutError(
            request = Mock()            
        )):
        with patch("builtins.input", side_effect = ["1", "Test ticket", "2"]):
            main_module.main()
            captured = capsys.readouterr()
        assert "Groq API request timed out." in captured.out
        assert "Please try again." in captured.out

def test_unexpected_error(capsys):
    with patch.object(
        main_module, 
        "ticket_classification",
        side_effect = RuntimeError(
            "Run Time Error"     
        )):
        with patch("builtins.input", side_effect = ["1", "Test ticket", "2"]):
            main_module.main()
            captured = capsys.readouterr()
        assert "An unexpected error occurred, error : Run Time Error" in captured.out


def test_invalid_json_response(capsys):
    with patch.object(
        main_module, 
        "ticket_classification",
        side_effect = JSONDecodeError(
            "Json Decode Error",
            "example.json",
            1     
        )):
        with patch("builtins.input", side_effect = ["1", "Test ticket", "2"]):
            main_module.main()
            captured = capsys.readouterr()
        assert "Unable to Process the LLM response" in captured.out
        assert "The response was not valid JSON" in captured.out

def test_invalid_validation(capsys):
    with patch.object(
        main_module, 
        "ticket_classification",
        side_effect = JSONDecodeError(
            "Json Decode Error",
            "example.json",
            1     
        )):
        with patch("builtins.input", side_effect = ["1", "Test ticket", "2"]):
            main_module.main()
            captured = capsys.readouterr()
        assert "Unable to Process the LLM response" in captured.out
        assert "The response was not valid JSON" in captured.out

def raise_validation_error(_):
    return TicketClassification.model_validate({
        "category": "Application",
        "priority": "Urgent",
        "needs_human": True
    })


def test_invalid_validation(capsys):
    with patch.object(
        main_module, 
        "ticket_classification",
        side_effect = raise_validation_error):
        with patch("builtins.input", side_effect = ["1", "Test ticket", "2"]):
            main_module.main()
            captured = capsys.readouterr()
        assert "The LLM response failed validation." in captured.out
        assert "Unable to process the classification." in captured.out


