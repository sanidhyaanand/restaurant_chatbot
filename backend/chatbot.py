# chatbot.py - Chatbot Logic with LLM-based Intent Handling

import json
import requests
from dotenv import load_dotenv
import os 

from .functions import get_restaurants, get_availability, create_reservation, cancel_reservation

from .sys_prompt import SYSTEM_PROMPT

load_dotenv()

MODEL_API_KEY = os.getenv('MODEL_API_KEY')
MODEL_API_URL = os.getenv('MODEL_API_URL')

# Tool mapping
tool_functions = {
    "get_restaurants": get_restaurants,
    "get_availability": get_availability,
    "create_reservation": create_reservation,
    "cancel_reservation": cancel_reservation
}

# System prompt for tool calling
tool_prompt = SYSTEM_PROMPT

# chat history storing variable, in a sense. Stores user inputs, tool calls by the model and further iterations of the same
messages = [
            {
                "role": "system",
                "content" : tool_prompt
            }
        ]

def call_huggingface_llama(messages, max_tokens=200):
    """Calls the Hugging Face LLaMA API with a given prompt."""
    payload = {
        "model": "accounts/fireworks/models/llama-v3p1-8b-instruct",
        "max_tokens": 16384,
        "top_p": 1,
        "top_k": 40,
        "presence_penalty": 0,
        "frequency_penalty": 0,
        "temperature": 0.6,
        "messages" : messages,
    }
    headers = {
        "Accept": "application/json",
        "Content-Type": "application/json",
        "Authorization": f"Bearer {MODEL_API_KEY}"
    }

    response = requests.request("POST", MODEL_API_URL, headers=headers, data=json.dumps(payload))

    # pprintpp.pprint(response.content)
    
    if response.status_code != 200:
        return f"Error: {response.status_code}, {response.text}"
    
    return response.json()['choices'][0]['message']['content']

def chatbot_response(user_input):
    """Handles chat with tool calling and responses via Hugging Face's LLaMA API."""
    messages.append(
         {
                "role": "user",
                "content": f"{user_input}"
            }
    )
    response_text = call_huggingface_llama(messages).strip()
    messages.append(
                    {
                        "role": "AI",
                        "content": response_text
                    }
                )
    try:
        function_calls = json.loads(response_text)
        print(function_calls)

        if not isinstance(function_calls, list):
            raise ValueError("Expected a list of function calls.")

        results = []
        for function_call in function_calls:
            function_name = function_call.get("function")
            arguments = function_call.get("arguments", {})

            if function_name in tool_functions:
                function_result = tool_functions[function_name](**arguments)
                print(function_result)
                results.append(f"🔧 {function_name} executed: {function_result}")
                messages.append(
                    {
                        "role": "tool",
                        "content": f"The tool returned :  + {str(function_result)}. Use this now to answer the user query! Do not miss any information."
                    }
                )       

        # Continue conversation after all function calls
        # print(results)
        # follow_up_prompt = (
        #     f"User asked: {user_input}\n"
        #     f"AI used the tools and got {results}. Continue the conversation."
        # )
        # print(messages)
        follow_up_text = call_huggingface_llama(messages).strip()

        return follow_up_text

    except (json.JSONDecodeError, ValueError):
        return response_text  # Normal chatbot response if not a function call

    return "I didn't understand that."