from tkinter import Tk, filedialog
import json


def select_json_file() -> str | None:
    root = Tk()
    root.withdraw()

    file_path = filedialog.askopenfilename(
        title="Select Ticket JSON File",
        filetypes=[("JSON Files", "*.json")]
    )

    root.destroy()

    return file_path if file_path else None


def read_json_file(file_path: str) -> list:
    with open(file_path, "r", encoding="utf-8") as file:
        data = json.load(file)
        if not isinstance(data, list):
            raise ValueError("JSON file must contain a list of ticket records")

        for index, record in enumerate(data):
            if not isinstance(record, dict):
                raise ValueError(f"Record at position {index} must be an object")

            if "record_id" not in record:
                raise ValueError(f"Record at position {index} is missing record_id")

            if "description" not in record:
                raise ValueError(f"Record at position {index} is missing description")

            if not isinstance(record["record_id"], int) or isinstance(record["record_id"], bool):
                raise ValueError(f"record_id at position {index} must be an integer")

            if not isinstance(record["description"], str) or not record["description"].strip():
                raise ValueError(f"description at position {index} must be a non-empty string")

    return data