# Step 1: Database Configuration (Render PostgreSQL)
# database.py
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

# Step 2: Define Models (models.py)
from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, UniqueConstraint
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base, engine

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    phone = Column(String, unique=True, nullable=False)
    email = Column(String, unique=True, nullable=False)
    reservations = relationship("Reservation", back_populates="user")

# Similar structure for Restaurant, Table, Reservation models...

Base.metadata.create_all(bind=engine)

# Step 3: Flask API (app.py)
from flask import Flask, request, jsonify
from functions import get_restaurants, get_availability, create_reservation, cancel_reservation

app = Flask(__name__)

@app.route("/restaurants", methods=["GET"])
def restaurants():
    return jsonify(get_restaurants(**request.args))

@app.route("/availability", methods=["GET"])
def availability():
    return jsonify(get_availability(**request.args))

@app.route("/reserve", methods=["POST"])
def reserve():
    data = request.json
    return jsonify(create_reservation(**data))

@app.route("/cancel", methods=["POST"])
def cancel():
    data = request.json
    return jsonify(cancel_reservation(**data))

if __name__ == "__main__":
    app.run(debug=True)

# Step 4: Streamlit Frontend (frontend/streamlit_app.py)
import streamlit as st
import requests

st.title("Restaurant Reservation Chatbot")

if "messages" not in st.session_state:
    st.session_state["messages"] = []

for msg in st.session_state["messages"]:
    st.chat_message(msg["role"]).markdown(msg["content"])

user_input = st.chat_input("Type your message...")
if user_input:
    st.session_state["messages"].append({"role": "user", "content": user_input})
    response = requests.post("http://backend-service-url/chat", json={"message": user_input}).json()
    st.session_state["messages"].append({"role": "assistant", "content": response})
    st.chat_message("assistant").markdown(response)