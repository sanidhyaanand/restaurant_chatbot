# app.py - Flask API for Restaurant Chatbot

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