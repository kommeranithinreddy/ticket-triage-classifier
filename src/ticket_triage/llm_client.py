from dotenv import load_dotenv
import os
import groq

model = "openai/gpt-oss-20b"

def get_api_key() -> str:
    load_dotenv()
    api_key = os.environ.get("GROQ_API_KEY")
    
    if not api_key:
        raise ValueError("API key not found")

    return api_key




def create_groq_client(api_key : str) -> groq.Client :
    client = groq.Client(
        api_key = api_key
    )
    return client

def chat_completion(system_prompt, user_prompt, response_format):
    client = create_groq_client(get_api_key())
    response = client.chat.completions.create(
        model = model,
        messages = [{
            "role" : "system",
            "content" : system_prompt
        },{
            "role" : "user",
            "content" : user_prompt
        },
        ],
        response_format = response_format
    )

    return response

