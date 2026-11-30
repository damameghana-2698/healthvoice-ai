from flask import Flask, request, jsonify, send_from_directory

app = Flask(__name__, static_folder="frontend")

# Basic health information for the prototype
HEALTH_INFO = {
    "fever": "Fever can have many causes. Rest, drink fluids, and monitor your temperature. Seek medical advice if it is severe or persistent.",
    "headache": "Headaches can have different causes. Rest, drink water, and seek medical advice if severe or sudden.",
    "cold": "For common cold symptoms, rest and drink fluids. Consult a healthcare professional if symptoms worsen.",
    "cough": "A cough can have several causes. Stay hydrated and seek medical advice if you have breathing difficulty.",
    "water": "Drinking enough water helps maintain hydration. Your daily needs depend on your body and activity.",
    "medicine": "Always take medicines according to a qualified healthcare professional's instructions."
}

@app.route("/")
def home():
    return send_from_directory("frontend", "index.html")

@app.route("/api/health")
def health():
    return jsonify({
        "status": "running",
        "project": "HealthVoice AI"
    })

@app.route("/api/ask", methods=["POST"])
def ask():
    data = request.get_json(silent=True) or {}
    question = data.get("question", "").lower().strip()

    if not question:
        return jsonify({"answer": "Please ask a health-related question."}), 400

    answer = (
        "I can provide general health information. "
        "Please consult a qualified healthcare professional for medical advice."
    )

    for keyword, information in HEALTH_INFO.items():
        if keyword in question:
            answer = information
            break

    return jsonify({
        "question": question,
        "answer": answer,
        "assistant": "HealthVoice AI"
    })

@app.route("/api/topics")
def topics():
    return jsonify({
        "topics": list(HEALTH_INFO.keys())
    })

@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Page not found"}), 404

@app.errorhandler(500)
def server_error(error):
    return jsonify({"error": "Something went wrong"}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=3000, debug=False)
