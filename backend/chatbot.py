# chatbot.py - Chatbot Logic with LLM-based Intent Handling

import json
import requests
from functions import get_restaurants, get_availability, create_reservation, cancel_reservation
from dotenv import load_dotenv

load_dotenv()

# Hugging Face API details
MODEL_API_KEY = "your_huggingface_MODEL_MODEL_API_KEY"  # Replace with actual API key
MODEL_API_URL = "https://api.fireworks.ai/inference/v1/chat/completions"

# Tool mapping
TOOL_FUNCTIONS = {
    "get_restaurants": get_restaurants,
    "get_availability": get_availability,
    "create_reservation": create_reservation,
    "cancel_reservation": cancel_reservation
}

# System prompt for tool calling
SYSTEM_PROMPT = """
You are an intelligent restaurant reservation assistant. Your task is to process user queries and utilize the following tools as needed:

1. get_restaurants(location, price, restaurant_type, cuisine) - Retrieve restaurants based on user preferences.
2. get_availability(restaurant_name, num_seats, date, time) - Check if a table is available.
3. create_reservation(email, restaurant_name, num_seats, date, time) - Create a reservation.
4. cancel_reservation(email, date, restaurant_name) - Cancel an existing reservation.

IMPORTANT:
- When calling a tool, return only a JSON object with function and arguments, no additional text.
- If no tool call is needed, respond naturally.
"""

MESSAGES = [
    {"role": "system", "content": SYSTEM_PROMPT}
]

def call_llama(messages):
    """Calls the Hugging Face LLaMA API with a given message history."""
    payload = {
        "model": "accounts/fireworks/models/llama-v3p1-8b-instruct",
        "max_tokens": 512,
        "temperature": 0.6,
        "messages": messages,
    }
    headers = {
        "Authorization": f"Bearer {MODEL_MODEL_API_KEY}",
        "Content-Type": "application/json"
    }
    response = requests.post(MODEL_API_URL, headers=headers, json=payload)
    return response.json().get("choices", [{}])[0].get("message", {}).get("content", "")

def chatbot_response(user_input):
    """Processes user input and determines whether to call a tool or return a direct response."""
    MESSAGES.append({"role": "user", "content": user_input})
    response_text = call_llama(MESSAGES).strip()
    MESSAGES.append({"role": "assistant", "content": response_text})
    
    try:
        function_calls = json.loads(response_text)
        if not isinstance(function_calls, list):
            raise ValueError("Expected a list of function calls.")

        results = []
        for function_call in function_calls:
            function_name = function_call.get("function")
            arguments = function_call.get("arguments", {})
            if function_name in TOOL_FUNCTIONS:
                function_result = TOOL_FUNCTIONS[function_name](**arguments)
                results.append(function_result)
                MESSAGES.append({"role": "tool", "content": json.dumps(function_result)})
        
        follow_up_text = call_llama(MESSAGES).strip()
        return follow_up_text
    except json.JSONDecodeError:
        return response_text

    return "I didn't understand that."
