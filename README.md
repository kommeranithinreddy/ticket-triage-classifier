# Ticket Triage Classifier

A Python-based support ticket classification application that uses Large Language Models (LLMs) to automatically categorize IT support tickets, determine their priority, and identify whether human intervention is required.

The application supports individual ticket classification and batch processing through JSON files. It validates LLM responses, handles API failures, and stores accepted tickets in a SQLite database.

## Features

### 1. Ticket Classification

- Accepts support ticket descriptions through a command-line interface.
- Uses the Groq API to classify tickets.
- Identifies ticket categories:
  - Application
  - Network
  - Hardware
  - Access
  - Other
- Assigns priority levels:
  - Low
  - Medium
  - High
  - Critical
- Determines whether human intervention is required.
- Identifies whether an input is a valid IT support request.
- Provides rejection reasons for invalid inputs.

### 2. Structured Output and Validation

- Uses JSON Schema for structured LLM responses.
- Validates classification results using Pydantic.
- Rejects unexpected fields and invalid classification values.
- Validates ticket descriptions before sending them to the LLM.
- Handles malformed JSON and invalid LLM responses.

### 3. API Integration and Error Handling

- Integrates with the Groq Python SDK.
- Loads API credentials securely through environment variables.
- Handles API errors, including:
  - Rate limits
  - Connection failures
  - Request timeouts
  - Authentication errors
  - Server errors
- Implements retry-delay handling for rate limits.

### 4. Persistent Storage

- Uses SQLite for persistent ticket storage.
- Automatically initializes the database and creates the required table.
- Stores accepted tickets with:
  - Ticket ID
  - Description
  - Category
  - Priority
  - Human intervention requirement
  - Creation timestamp
- Generates unique ticket IDs.
- Preserves ticket records across application restarts.

### 5. Ticket Management

- Create support tickets.
- View all stored tickets.
- View individual ticket details.
- Display ticket information in a readable format.

### 6. Batch Processing

- Select JSON files through a native file selection dialog using Tkinter.
- Read multiple ticket records from a selected JSON file.
- Validate the JSON structure and individual records.
- Process each ticket independently.
- Save accepted tickets to SQLite.
- Reject invalid support requests with a reason.
- Skip failed records and continue processing.
- Display a batch summary containing successful, rejected, and failed records.

### 7. Automated Testing

- Uses pytest for automated testing.
- Tests ticket input validation.
- Tests database operations.
- Tests API exception handling.
- Tests batch-processing behaviour.
- Uses mocking to simulate API failures without making actual API calls.

**Current test status: 33 tests passing.**

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| Groq API | LLM integration |
| Groq Python SDK | API communication |
| Pydantic | Data validation |
| JSON Schema | Structured LLM responses |
| SQLite | Persistent storage |
| Tkinter | File selection dialog |
| pytest | Automated testing |
| python-dotenv | Environment variable management |

## Project Structure

```text
ticket-triage-classifier/
│
├── src/
│   └── ticket_triage/
│       ├── __init__.py
│       ├── classifier.py
│       ├── database.py
│       ├── file_handler.py
│       ├── llm_client.py
│       ├── main.py
│       ├── models.py
│       └── validation.py
│
├── tests/
│   ├── test_batch_processing.py
│   ├── test_database.py
│   ├── test_retry_delay.py
│   └── test_validation.py
│
├── data/
│   └── tickets.db
│
├── evaluation/
│
├── .env
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/kommeranithinreddy/ticket-triage-classifier.git
cd ticket-triage-classifier
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the API key

Create a `.env` file in the project root.

Add your Groq API key:

```env
GROQ_API_KEY=your_groq_api_key_here
```

Get an API key from the [Groq Console](https://console.groq.com/).

**Important:** Never commit your `.env` file or expose your API key.

## Run the Application

From the project root:

```powershell
python -m src.ticket_triage.main
```

## Batch Processing

The application allows users to select a JSON file through a file selection dialog.

### Supported JSON structure

```json
[
    {
        "record_id": 1,
        "description": "Unable to connect to VPN"
    },
    {
        "record_id": 2,
        "description": "My laptop screen is flickering"
    },
    {
        "record_id": 3,
        "description": "I need access to the Finance application"
    }
]
```

Each record must contain:

- `record_id`: An integer identifying the input record.
- `description`: A non-empty ticket description.

The application validates the input structure before processing.

### Batch Processing Workflow

1. Select a JSON file.
2. Load and validate the records.
3. Send each description to the LLM.
4. Validate the classification response.
5. Save accepted tickets to SQLite.
6. Reject invalid support requests.
7. Continue processing when individual records fail.
8. Display the final batch summary.

## Example

**Input:**

```text
The payment application crashes whenever I try to submit a transaction.
```

**Classification Output:**

```text
Description : The payment application crashes whenever I try to submit a transaction.
Category    : Application
Priority    : High
Needs Human : True
```

## Run Tests

Run the complete test suite:

```powershell
python -m pytest -v
```

Run a specific test file:

```powershell
python -m pytest tests/test_database.py -v
```

## How It Works

### Individual Ticket Processing

1. The user enters a support ticket description.
2. The application validates the input.
3. The description is sent to the Groq API.
4. The LLM classifies the ticket using predefined instructions.
5. The response is returned in a structured JSON format.
6. Pydantic validates the response.
7. The application checks whether the input is a valid support request.
8. Accepted tickets are saved to SQLite.
9. The classification results are displayed.

### Batch Ticket Processing

1. The user selects a JSON file.
2. The application reads and validates the records.
3. Each record is processed independently.
4. The LLM classifies each ticket.
5. Valid tickets are saved to SQLite.
6. Invalid tickets are rejected.
7. Failed records are skipped without stopping the batch.
8. A summary displays the processing results.

## Current Development Status

### Completed

- [x] LLM integration with Groq
- [x] Structured JSON responses
- [x] Pydantic validation
- [x] Ticket input validation
- [x] Semantic validation of support requests
- [x] API exception handling
- [x] Rate-limit retry-delay handling
- [x] SQLite database initialization
- [x] Persistent ticket storage
- [x] Ticket creation and retrieval
- [x] Ticket details formatting
- [x] JSON file selection
- [x] JSON file reading and validation
- [x] Batch ticket classification
- [x] Batch error handling and recovery
- [x] Batch processing summary
- [x] Automated tests (33 passing)

### Planned

- [ ] CSV batch processing
- [ ] Human review and correction of classifications
- [ ] Evaluation dataset
- [ ] Classification quality evaluation
- [ ] Additional automated tests

## Final Project Scope

The final application will focus on five major areas:

1. **Persistent Storage:** Store and retrieve classified tickets using SQLite.
2. **Ticket Management:** Create tickets and view stored ticket information.
3. **Batch Processing:** Import and process multiple tickets from JSON and CSV files.
4. **Human Review and Correction:** Allow users to review and correct LLM-generated classifications.
5. **Evaluation:** Evaluate classification quality using a dedicated dataset and measurable results.

The project will remain a Python command-line application. A web interface, ticket lifecycle management, and reporting dashboards are outside the current scope.

## Security

- API credentials are stored in environment variables.
- `.env` is excluded from version control.
- Database operations use parameterized SQL queries.
- Ticket descriptions are treated as untrusted input when constructing LLM prompts.