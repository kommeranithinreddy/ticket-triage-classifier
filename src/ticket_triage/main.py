from .classifier import ticket_classification, get_retry_delay, wait_for_retry
from groq import RateLimitError, APIConnectionError, APIStatusError, AuthenticationError, PermissionDeniedError, InternalServerError, BadRequestError, NotFoundError, UnprocessableEntityError, APITimeoutError
from json import JSONDecodeError
from pydantic import ValidationError
import json
from pathlib import Path
from .database import initialize_database, save_ticket, get_all_tickets, get_ticket_by_id
from .file_handler import select_file, read_json_file, read_csv_file

def display_ticket(ticket: tuple) -> None:
    ticket_id, description, category, priority, needs_human, created_at = ticket

    print("\n========== TICKET DETAILS ==========")
    print(f"Ticket ID    : TKT-{ticket_id:04d}")
    print(f"Description  : {description}")
    print(f"Category     : {category}")
    print(f"Priority     : {priority}")
    print(f"Needs Human  : {'Yes' if needs_human else 'No'}")
    print(f"Created At   : {created_at}")
    print("====================================")


def process_batch(tickets: list) -> None:
    total = len(tickets)
    successful = 0
    rejected = 0
    failed = 0

    for record in tickets:
        record_id = record["record_id"]
        description = record["description"].strip()

        print(f"\nProcessing Record {record_id}...")

        try:
            ticket = ticket_classification(description)

            if not ticket.is_valid_ticket:
                print(f"Record {record_id}: Rejected")
                print(f"Reason: {ticket.rejection_reason}")
                rejected += 1
                continue

            ticket_id = save_ticket(
                description,
                ticket.category,
                ticket.priority,
                ticket.needs_human
            )

            print(f"Record {record_id}: Successfully saved as TKT-{ticket_id:04d}")
            successful += 1

        except RateLimitError as e:
            print(f"Record {record_id}: Rate limit exceeded - {e}")
            failed += 1

        except APITimeoutError as e:
            print(f"Record {record_id}: API request timed out")
            failed += 1

        except APIConnectionError as e:
            print(f"Record {record_id}: API connection failed")
            failed += 1

        except APIStatusError as e:
            print(f"Record {record_id}: API error ({e.status_code})")
            failed += 1

        except (JSONDecodeError, ValidationError, ValueError) as e:
            print(f"Record {record_id}: Invalid classification response - {e}")
            failed += 1

        except Exception as e:
            print(f"Record {record_id}: Unexpected error - {type(e).__name__}: {e}")
            failed += 1

    print("\n========== BATCH SUMMARY ==========")
    print(f"Total Records : {total}")
    print(f"Successful    : {successful}")
    print(f"Rejected      : {rejected}")
    print(f"Failed        : {failed}")
    print("===================================")


greetings = '''
================================
       TICKET TRIAGE SYSTEM
================================

1. Create Ticket
2. View All Tickets
3. View Ticket Details
4. Batch Processing
5. Exit

Select an option:
'''

def main():
    initialize_database()
    while True:
        user_input = input(greetings)
        if user_input == '1':
            try:
                user_prompt = input("Enter your support ticket: ").strip()
                ticket = ticket_classification(user_prompt)
                if ticket.is_valid_ticket:
                    ticket_id = save_ticket(user_prompt, ticket.category, ticket.priority, ticket.needs_human)
                    print(f"Ticket ID : TKT-{ticket_id:04d}")
                    print("Description : ", user_prompt)
                    print("Category : ",ticket.category)
                    print("Priority : ",ticket.priority)
                    print("Needs Human Requirement : ",ticket.needs_human)
                else:
                    print("Ticket creation is rejected. Please provide the correct details.")
                    print(f"Reason for the Ticket Rejection: {ticket.rejection_reason}")

            except RateLimitError as e:
                delay = get_retry_delay(e) or 30
                wait_for_retry(delay)
            except APITimeoutError as e:
                print("Groq API request timed out.")
                print("Please try again.")
            except APIConnectionError as e:
                print("Unable to connect to the Groq API")
                print("Please check your internet connection and try again")
            except AuthenticationError as e:
                print("Authentication Failed")
                print("Please check your Groq API key configuration")
            except PermissionDeniedError as e:
                print(f"Permission Denied Error ({e.status_code}): {e}")
            except InternalServerError as e:
                print("Groq Server is temporarily unavailable")
                print("Please try again later")
            except BadRequestError as e:
                print("Invalid API request")
                print("Please check the request configuration")
            except NotFoundError as e:
                print("Request resource Not Found")
                print("Please check and try again")
            except UnprocessableEntityError as e:
                print("Request cannot be processed")
                print("Please check and try again")
            except APIStatusError as e:
                print(f"API Error ({e.status_code}): {e}")
            except JSONDecodeError as e:
                print("Unable to Process the LLM response")
                print("The response was not valid JSON")
            except ValidationError as e:
                print("The LLM response failed validation.")
                print("Unable to process the classification.")
            except ValueError as e:
                print(f"Invalid ticket: {e}")
            except Exception as e:
                print(f"An unexpected error occurred, error : {e}")
        elif user_input == '2':
            tickets = get_all_tickets()
            for ticket in tickets:
                display_ticket(ticket)

        elif user_input == '3':
            try:
                ticket_id = int(input("Enter ticket id to get the details: "))
                result = get_ticket_by_id(ticket_id)
                if result is not None:
                    display_ticket(result)
                else:
                    print("No ticket is available with ID:", ticket_id)
            except ValueError:
                print("Invalid ticket ID. Please enter a numeric ID.")

        elif user_input == '4':
            file_path = select_file()
            file_extension = Path(file_path).suffix.lower()
            
            if file_path:  
                try:
                    if file_extension == ".json":
                        tickets = read_json_file(file_path)

                    elif file_extension == ".csv":
                        tickets = read_csv_file(file_path)

                    else:
                        raise ValueError("Unsupported file format")

                    print(f"Successfully loaded {len(tickets)} ticket records.")
                    process_batch(tickets)

                except json.JSONDecodeError:
                    print("Invalid JSON file. Please check its syntax.")
                except ValueError as e:
                    print(f"Invalid file structure: {e}")
                except OSError as e:
                    print(f"Unable to read file: {e}")
            else:
                print("No file selected.")

        elif user_input == '5':
            break
        else:
            print("Invalid input please try again")

        

if __name__ == "__main__":
    main()
    
