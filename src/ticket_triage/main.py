from .classifier import ticket_classification, get_retry_delay, wait_for_retry
from groq import RateLimitError, APIConnectionError, APIStatusError, AuthenticationError, PermissionDeniedError, InternalServerError, BadRequestError, NotFoundError, UnprocessableEntityError, APITimeoutError
from json import JSONDecodeError
from pydantic import ValidationError
from .database import initialize_database, save_ticket, get_all_tickets, get_ticket_by_id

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


greetings = '''
================================
       TICKET TRIAGE SYSTEM
================================

1. Create Ticket
2. View All Tickets
3. View Ticket Details
4. Exit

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
            break
        else:
            print("Invalid input please try again")

        

if __name__ == "__main__":
    main()
    
