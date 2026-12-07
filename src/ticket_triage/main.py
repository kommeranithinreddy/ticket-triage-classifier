from .classifier import ticket_classification


greetings = '''
Please provide your input to continue:
1 - Raise a request,
2 - quit
'''

def main():
    while True:
        user_input = input(greetings)
        if user_input == '1':
            user_prompt = input("Enter your support ticket: ")
            ticket = ticket_classification(user_prompt)
            print("Description : ", user_prompt)
            print("Category : ",ticket.category)
            print("Priority : ",ticket.priority)
            print("Needs Human Requirement : ",ticket.needs_human)
        elif user_input == '2':
            break
        else:
            print("Invalid input please try again")

if __name__ == "__main__":
    main()
    
