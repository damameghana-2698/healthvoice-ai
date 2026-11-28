import os
import base64

from flask import Flask, request, jsonify, send_from_directory
from openai import OpenAI

app = Flask(__name__, static_folder="frontend")

# Limit uploaded audio to 25 MB (OpenAI transcription limit)
app.config["MAX_CONTENT_LENGTH"] = 25 * 1024 * 1024

ALLOWED_AUDIO_EXTENSIONS = {
    "mp3", "mp4", "mpeg", "mpga", "m4a", "wav", "webm", "ogg"
}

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


def get_client():
    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        raise ValueError("OpenAI API key is missing")

    return OpenAI(api_key=api_key)


def translate_text(client, text, target_language):
    """Translate text into English or Telugu and return only the translation."""
    response = client.responses.create(
        model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
        instructions=f"""
        Translate the provided text into {target_language}.
        Preserve the original meaning.
        Use natural, simple language.
        Preserve medical terminology accurately.
        Return only the translation.
        """,
        input=text,
        max_output_tokens=500
    )
    return response.output_text.strip()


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

    if not isinstance(question, str) or not question.strip():
        return jsonify({
            "answer": "Please enter a valid question."
        }), 400

    question = question.strip()

    if len(question) > 2000:
        return jsonify({
            "answer": "Question must be under 2000 characters."
        }), 400

    try:
        client = get_client()

        response = client.responses.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
            instructions="""
            You are HealthVoice AI.

            Respond in the same language as the user,
            including English and Telugu.

            Give simple general health information.

            Do not diagnose diseases or prescribe medicines.
            Do not recommend medication dosages.
            Do not replace a qualified doctor.

            For emergencies, advise immediate professional help.

            Keep answers short and understandable.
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
        app.logger.exception("Health AI error")

        return jsonify({
            "answer": "AI service is temporarily unavailable."
        }), 502


# TEXT TRANSLATION
@app.route("/api/translate", methods=["POST"])
def translate():

    data = request.get_json(silent=True) or {}

    text = data.get("text", "")
    target_language = data.get("target_language", "Telugu")

    if not isinstance(text, str) or not text.strip():
        return jsonify({
            "error": "Please enter text."
        }), 400

    text = text.strip()

    if len(text) > 2000:
        return jsonify({
            "error": "Text must be under 2000 characters."
        }), 400

    if target_language not in ["English", "Telugu"]:
        return jsonify({
            "error": "Choose English or Telugu."
        }), 400

    try:
        client = get_client()
        translated = translate_text(client, text, target_language)

        return jsonify({
            "original_text": text,
            "translated_text": translated,
            "target_language": target_language
        })

    except ValueError:
        return jsonify({
            "error": "Translation service is not configured."
        }), 503

    except Exception:
        app.logger.exception("Translation error")

        return jsonify({
            "error": "Translation service is unavailable."
        }), 502


# VOICE TRANSLATION
# Flow: audio upload -> speech-to-text -> translation -> (optional) spoken audio
@app.route("/api/voice-translate", methods=["POST"])
def voice_translate():

    audio_file = request.files.get("audio")
    target_language = request.form.get("target_language", "Telugu")
    speak = request.form.get("speak", "true").lower() == "true"

    if audio_file is None or not audio_file.filename:
        return jsonify({
            "error": "Please upload an audio recording."
        }), 400

    extension = audio_file.filename.rsplit(".", 1)[-1].lower()

    if extension not in ALLOWED_AUDIO_EXTENSIONS:
        return jsonify({
            "error": "Unsupported audio format."
        }), 400

    if target_language not in ["English", "Telugu"]:
        return jsonify({
            "error": "Choose English or Telugu."
        }), 400

    audio_bytes = audio_file.read()

    if not audio_bytes:
        return jsonify({
            "error": "The audio recording is empty."
        }), 400

    try:
        client = get_client()

        # 1) Speech to text (language is auto-detected: English / Telugu)
        transcription = client.audio.transcriptions.create(
            model=os.getenv("OPENAI_TRANSCRIBE_MODEL", "gpt-4o-mini-transcribe"),
            file=(audio_file.filename, audio_bytes, audio_file.mimetype)
        )
        original_text = transcription.text.strip()

        if not original_text:
            return jsonify({
                "error": "Could not understand the audio. Please try again."
            }), 422

        if len(original_text) > 2000:
            return jsonify({
                "error": "Speech is too long. Please keep it shorter."
            }), 400

        # 2) Translate the transcript
        translated_text = translate_text(client, original_text, target_language)

        result = {
            "original_text": original_text,
            "translated_text": translated_text,
            "target_language": target_language
        }

        # 3) Text to speech (optional) - returned as base64 MP3
        if speak:
            try:
                speech = client.audio.speech.create(
                    model=os.getenv("OPENAI_TTS_MODEL", "gpt-4o-mini-tts"),
                    voice=os.getenv("OPENAI_TTS_VOICE", "alloy"),
                    input=translated_text,
                    response_format="mp3"
                )
                result["audio_base64"] = base64.b64encode(
                    speech.read()
                ).decode("utf-8")
                result["audio_format"] = "mp3"
            except Exception:
                # Text result is still useful even if speech output fails
                app.logger.exception("Text-to-speech error")
                result["audio_base64"] = None
                result["audio_error"] = "Could not generate spoken audio."

        return jsonify(result)

    except ValueError:
        return jsonify({
            "error": "Voice translation service is not configured."
        }), 503

    except Exception:
        app.logger.exception("Voice translation error")

        return jsonify({
            "error": "Voice translation service is unavailable."
        }), 502


# HEALTH TOPICS
@app.route("/api/topics")
def topics():
    return jsonify({
        "topics": list(HEALTH_INFO.keys())
    })


# ERROR HANDLERS
@app.errorhandler(404)
def not_found(error):
    return jsonify({
        "error": "Page not found"
    }), 404


@app.errorhandler(413)
def file_too_large(error):
    return jsonify({
        "error": "Audio file is too large (max 25 MB)."
    }), 413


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
