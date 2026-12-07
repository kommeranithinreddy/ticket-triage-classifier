# Ticket Triage Classifier

A Python-based support ticket classification application that uses an LLM to automatically categorize support tickets, determine their priority, and identify whether human intervention is required.

## Features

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
- Uses structured JSON output with JSON Schema.
- Validates classification results using Pydantic.
- Loads API credentials securely through environment variables.

## Tech Stack

- Python
- Groq API
- Groq Python SDK
- Pydantic
- JSON Schema
- python-dotenv

## Project Structure

```text
ticket-triage-classifier/
│
├── src/
│   └── ticket_triage/
│       ├── __init__.py
│       ├── classifier.py
│       ├── llm_client.py
│       ├── main.py
│       └── models.py
│
├── tests/
├── data/
├── evaluation/
│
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

From the project root, execute:

```bash
python -m src.ticket_triage.main
```

## Example

**Input:**

```text
The payment application crashes whenever I try to submit a transaction.
```

**Output:**

```text
Description : The payment application crashes whenever I try to submit a transaction.
Category : Application
Priority : High
Needs Human Requirement : True
```

## How It Works

1. The user enters a support ticket description.
2. The application sends the ticket to the Groq API.
3. The LLM classifies the ticket using predefined instructions.
4. The response is returned in a structured JSON format.
5. Pydantic validates the classification.
6. The application displays the results.

## Current Status

The initial classification workflow is implemented and working.

Planned improvements include:

- API exception handling and retry logic.
- Improved logging and application reliability.
- Automated tests.
- Evaluation dataset and classification accuracy analysis.

## License

This project is currently developed for educational and portfolio purposes.