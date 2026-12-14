from .classifier import ticket_classification, get_retry_delay, wait_for_retry
from groq import RateLimitError, APIConnectionError, APIStatusError, AuthenticationError, PermissionDeniedError, InternalServerError, BadRequestError, NotFoundError, UnprocessableEntityError, APITimeoutError
from json import JSONDecodeError
from pydantic import ValidationError


greetings = '''
Please provide your input to continue:
1 - Raise a request,
2 - quit
'''

def main():
    while True:
        user_input = input(greetings)
        if user_input == '1':
            try:
                user_prompt = input("Enter your support ticket: ")
                ticket = ticket_classification(user_prompt)
                if ticket.is_valid_ticket == True:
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
            break
        else:
            print("Invalid input please try again")

        

if __name__ == "__main__":
    main()
    
