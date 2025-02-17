# Directory Structure:
# - /backend
#     - app.py (Flask API)
#     - database.py (PostgreSQL connection & ORM models)
#     - models.py (SQLAlchemy models)
#     - functions.py (Business logic for reservations, availability, etc.)
#     - chatbot.py (LLM-based intent handling)
#     - requirements.txt (Python dependencies)
#     - .env.example (Example environment variables)
# - /frontend
#     - main.py (Streamlit UI)
# - .gitignore
# - README.md

# main.py - Streamlit UI for Restaurant Chatbot

import os

import streamlit as st
import requests
from dotenv import load_dotenv

load_dotenv()
# print(os.getenv("BACKEND_URL"))

BACKEND_URL = os.getenv("BACKEND_URL")  # Replace with actual backend URL


st.title("Restaurant Reservation Chatbot")

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state["messages"] = []

# Display previous messages
for msg in st.session_state["messages"]:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# User input handling
user_input = st.chat_input("Type your message...")

# if st.button("Send"):
#     response = requests.post(f"{BACKEND_URL}/chatbot", json={"message": user_input})
#     st.write(response.json().get("reply", "Error connecting to backend"))

if user_input:
    st.session_state["messages"].append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)
    
    # Send user input to backend
    response = requests.post(f"{BACKEND_URL}/chat", json={"message": user_input}).json()
    chatbot_reply = response.get("response", "Error: No response received.")
    
    # Display chatbot response
    with st.chat_message("assistant"):
        st.markdown(chatbot_reply)
    st.session_state["messages"].append({"role": "assistant", "content": chatbot_reply})