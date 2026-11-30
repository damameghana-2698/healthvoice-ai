from flask import Flask, request, jsonify, send_from_directory

app = Flask(__name__, static_folder="frontend")

HEALTH_INFO = {
    "fever": "Fever may cause high body temperature, sweating, chills and weakness. Rest, drink fluids and monitor your temperature.",
    "జ్వరం": "జ్వరం వల్ల శరీర ఉష్ణోగ్రత పెరగడం, చెమటలు, చలి మరియు నీరసం రావచ్చు. విశ్రాంతి తీసుకోండి, నీరు తాగండి.",
    
    "headache": "Headaches can cause pain in the head, pressure or discomfort. Rest and drink enough water.",
    "తలనొప్పి": "తలనొప్పి వల్ల తలలో నొప్పి లేదా ఒత్తిడి అనిపించవచ్చు.",
    
    "cold": "Common cold symptoms include sneezing, runny nose, sore throat and congestion.",
    "జలుబు": "జలుబు లక్షణాల్లో తుమ్ములు, ముక్కు కారడం, గొంతు నొప్పి ఉంటాయి.",
    
    "cough": "A cough can be caused by infections, allergies or irritation. Seek medical advice if you have breathing difficulty.",
    "దగ్గు": "దగ్గు ఇన్ఫెక్షన్లు, అలర్జీలు లేదా గొంతు ఇరిటేషన్ వల్ల రావచ్చు.",
    
    "diabetes": "Common symptoms of diabetes include increased thirst, frequent urination, increased hunger, unexplained weight loss, tiredness and blurred vision. A blood glucose test is needed for diagnosis.",
    "డయాబెటిస్": "మధుమేహం లక్షణాల్లో ఎక్కువ దాహం, తరచుగా మూత్రవిసర్జన, ఎక్కువ ఆకలి, కారణం లేకుండా బరువు తగ్గడం, అలసట మరియు చూపు మసకబారడం ఉండవచ్చు. నిర్ధారణ కోసం రక్తంలో గ్లూకోజ్ పరీక్ష అవసరం.",
    "మధుమేహం": "మధుమేహం లక్షణాల్లో ఎక్కువ దాహం, తరచుగా మూత్రవిసర్జన, ఎక్కువ ఆకలి, అలసట మరియు చూపు మసకబారడం ఉండవచ్చు.",
    "షుగర్": "డయాబెటిస్ లక్షణాల్లో ఎక్కువ దాహం, తరచుగా మూత్రవిసర్జన, అలసట మరియు ఎక్కువ ఆకలి ఉండవచ్చు.",
    
    "water": "Drinking enough water helps maintain hydration. Daily water needs vary from person to person.",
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
    question = data.get("question", "").strip().lower()

    if not question:
        return jsonify({
            "answer": "Please ask a health-related question."
        }), 400

    answer = (
        "I could not find information about that question. "
        "Try asking about fever, diabetes, headache, cold or cough. "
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
