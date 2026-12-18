from src.ticket_triage.file_handler import read_csv_file
import pytest

def test_read_csv_file(tmp_path):
    csv_file = tmp_path / "tickets.csv"

    csv_file.write_text(
        "record_id,description\n"
        "1,Unable to connect to VPN\n"
        "2,My laptop screen is flickering\n",
        encoding="utf-8"
    )

    tickets = read_csv_file(str(csv_file))

    assert len(tickets) == 2
    assert tickets[0]["record_id"] == 1
    assert tickets[0]["description"] == "Unable to connect to VPN"
    assert tickets[1]["record_id"] == 2



def test_read_csv_missing_columns(tmp_path):
    csv_file = tmp_path / "tickets.csv"

    csv_file.write_text(
        "id,description\n"
        "1,Unable to connect to VPN\n",
        encoding="utf-8"
    )

    with pytest.raises(ValueError):
        read_csv_file(str(csv_file))

def test_read_csv_invalid_record_id(tmp_path):
    csv_file = tmp_path / "tickets.csv"

    csv_file.write_text(
        "record_id,description\n"
        "abc,Unable to connect to VPN\n",
        encoding="utf-8"
    )

    with pytest.raises(ValueError, match="Invalid record_id"):
        read_csv_file(str(csv_file))

def test_read_csv_empty_description(tmp_path):
    csv_file = tmp_path / "tickets.csv"

    csv_file.write_text(
        "record_id,description\n"
        "1,   \n",
        encoding="utf-8"
    )

    with pytest.raises(ValueError, match="Invalid description"):
        read_csv_file(str(csv_file))