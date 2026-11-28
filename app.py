

import os

from flask import Flask, request, jsonify, send_from_directory
from openai import OpenAI

app = Flask(__name__, static_folder="frontend")

HEALTH_INFO = {
    "fever": "Fever information",
    "జ్వరం": "జ్వరం సమాచారం",
    "headache": "Headache information",
    "తలనొప్పి": "తలనొప్పి సమాచారం",
    "cold": "Cold information",
    "జలుబు": "జలుబు సమాచారం",
    "cough": "Cough information",
    "దగ్గు": "దగ్గు సమాచారం",
    "diabetes": "Diabetes information",
    "డయాబెటిస్": "డయాబెటిస్ సమాచారం",
    "మధుమేహం": "మధుమేహం సమాచారం",
    "షుగర్": "షుగర్ సమాచారం",
    "water": "Hydration information",
    "medicine": "Medicine safety information"
}


def get_openai_client():
    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        raise ValueError("OpenAI API key is missing.")

    return OpenAI(api_key=api_key)


@app.route("/")
def home():
    return send_from_directory("frontend", "index.html")


@app.route("/api/health")
def health():
    return jsonify({
        "status": "running",
        "project": "HealthVoice AI"
    })


# HEALTH AI ASSISTANT
@app.route("/api/ask", methods=["POST"])
def ask():
    data = request.get_json(silent=True) or {}

    question = data.get("question", "")

    if not isinstance(question, str):
        return jsonify({
            "answer": "Please enter a valid question."
        }), 400

    question = question.strip()

    if not question:
        return jsonify({
            "answer": "Please ask a health-related question."
        }), 400

    if len(question) > 2000:
        return jsonify({
            "answer": "Please keep your question under 2000 characters."
        }), 400

    try:
        client = get_openai_client()

        response = client.responses.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),

            instructions="""
            You are HealthVoice AI, a friendly healthcare
            information assistant.

            Understand and respond in the same language
            as the user's question, including Telugu and English.

            Provide clear, simple and helpful general health
            information.

            Do not diagnose diseases or prescribe medicines.
            Do not recommend medication dosages or treatment plans.
            Do not claim to replace a qualified doctor.

            For serious or emergency symptoms, advise the
            user to seek immediate professional medical help.

            Keep answers understandable and concise.
            """,

            input=question,
            max_output_tokens=350
        )

        return jsonify({
            "question": question,
            "answer": response.output_text.strip(),
            "assistant": "HealthVoice AI"
        })

    except ValueError:
        return jsonify({
            "answer": "AI service is not configured."
        }), 503

    except Exception:
        app.logger.exception("AI request failed")

        return jsonify({
            "answer": "Sorry, the AI service is temporarily unavailable. Please try again later."
        }), 502


# TEXT TRANSLATION
@app.route("/api/translate", methods=["POST"])
def translate():
    data = request.get_json(silent=True) or {}

    text = data.get("text", "")
    target_language = data.get("target_language", "Telugu")

    if not isinstance(text, str):
        return jsonify({
            "error": "Please enter valid text."
        }), 400

    text = text.strip()

    if not text:
        return jsonify({
            "error": "Please enter text to translate."
        }), 400

    if len(text) > 2000:
        return jsonify({
            "error": "Please keep the text under 2000 characters."
        }), 400

    allowed_languages = ["English", "Telugu"]

    if target_language not in allowed_languages:
        return jsonify({
            "error": "Choose English or Telugu."
        }), 400

    try:
        client = get_openai_client()

        response = client.responses.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),

            instructions=f"""
            Translate the supplied text into {target_language}.

            Preserve the original meaning.
            Use simple, natural and understandable language.
            Preserve important medical terminology accurately.
            Do not add extra medical advice.
            Return only the translated text.
            """,

            input=text,
            max_output_tokens=500
        )

        return jsonify({
            "original_text": text,
            "translated_text": response.output_text.strip(),
            "target_language": target_language,
            "assistant": "HealthVoice AI"
        })

    except ValueError:
        return jsonify({
            "error": "Translation service is not configured."
        }), 503

    except Exception:
        app.logger.exception("Translation failed")

        return jsonify({
            "error": "Translation service is temporarily unavailable."
        }), 502


# AVAILABLE HEALTH TOPICS
@app.route("/api/topics")
def topics():
    return jsonify({
        "topics": list(HEALTH_INFO.keys())
    })


# 404 ERROR
@app.errorhandler(404)
def not_found(error):
    return jsonify({
        "error": "Page not found"
    }), 404


# 500 ERROR
@app.errorhandler(500)
def server_error(error):
    return jsonify({
        "error": "Something went wrong"
    }), 500


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=3000,
        debug=False
    )
