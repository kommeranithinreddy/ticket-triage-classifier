

def validate_ticket_input(user_prompt: str) -> str:
    user_prompt = user_prompt.strip()
    if len(user_prompt) < 3:
        raise ValueError("Ticket description must contain at least 3 characters")
    elif len(user_prompt) > 500:
        raise ValueError("Requested prompt shouldn't exceed 500 characters")

    return user_prompt