from flask import Flask, request, jsonify
from flask_cors import CORS

from .chatbot import chatbot_response

app = Flask(__name__)
CORS(app)

@app.route("/chat", methods=["POST"])
def chat():
    data = request.json  # Get JSON data from frontend
    if not data or "message" not in data:
        return jsonify({"error": "Invalid request"}), 400  # Return JSON error response

    user_input = data["message"]
    response = chatbot_response(user_input)  # Call chatbot logic

    return jsonify({"response": response})  # Return JSON response

if __name__ == "__main__":
    app.run(debug=True)