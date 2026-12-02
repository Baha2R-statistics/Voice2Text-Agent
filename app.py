
import os
import sys
import time
import hmac
import tempfile
import threading
import logging
from pathlib import Path

# ---------------------------------------------------------
# Environment settings
# ---------------------------------------------------------

sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")

from flask import Flask, request, jsonify
from transcription_service import (
    TranscriptionService, MODEL_NAME, DEVICE, COMPUTE_TYPE, DEFAULT_LANGUAGE
)
from waitress import serve

# ---------------------------------------------------------
# Server settings
# ---------------------------------------------------------

HOST = "0.0.0.0"
PORT = 5000

API_KEY = os.environ.get("VOICE_API_KEY")

if not API_KEY:
    raise RuntimeError("VOICE_API_KEY is not configured.")

MAX_FILE_SIZE = 100 * 1024 * 1024

ALLOWED_EXTENSIONS = {
    ".m4a", ".mp3", ".wav", ".ogg",
    ".flac", ".aac", ".wma", ".mp4"
}

# ---------------------------------------------------------
# Flask settings
# ---------------------------------------------------------

app = Flask(__name__)
app.json.ensure_ascii = False
app.config["MAX_CONTENT_LENGTH"] = MAX_FILE_SIZE

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

model_lock = threading.Lock()

# ---------------------------------------------------------
# Load Whisper model
# ---------------------------------------------------------

print("Loading Whisper model...")

service = TranscriptionService()

print("Model loaded OK")

# ---------------------------------------------------------
# API authentication
# ---------------------------------------------------------

@app.before_request
def authenticate():

    provided_key = request.headers.get("X-API-Key", "")

    if not hmac.compare_digest(
        provided_key.encode("utf-8"),
        API_KEY.encode("utf-8")
    ):
        return jsonify({
            "success": False,
            "error": "Invalid API key."
        }), 401

# ---------------------------------------------------------
# Health check
# ---------------------------------------------------------

@app.route("/api/health", methods=["GET"])
def health():

    return jsonify({
        "success": True,
        "status": "online",
        "model": MODEL_NAME,
        "device": DEVICE,
        "compute_type": COMPUTE_TYPE,
        "offline": True,
        "busy": model_lock.locked()
    })

# ---------------------------------------------------------
# Transcription API
# ---------------------------------------------------------

@app.route("/api/transcribe", methods=["POST"])
def transcribe():

    start_time = time.perf_counter()

    if "file" not in request.files:
        return jsonify({
            "success": False,
            "error": "Audio file is required."
        }), 400

    audio_file = request.files["file"]

    if not audio_file.filename:
        return jsonify({
            "success": False,
            "error": "No file selected."
        }), 400

    extension = Path(audio_file.filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        return jsonify({
            "success": False,
            "error": "Unsupported audio format."
        }), 415

    language = request.form.get("language", DEFAULT_LANGUAGE)

    if language not in {"fa", "en", "auto"}:
        return jsonify({
            "success": False,
            "error": "Unsupported language."
        }), 400

    if language == "auto":
        language = None

    if not model_lock.acquire(blocking=False):
        return jsonify({
            "success": False,
            "error": "Server is busy."
        }), 503, {"Retry-After": "10"}

    try:

        with tempfile.TemporaryDirectory() as temp_dir:

            audio_path = Path(temp_dir) / ("input" + extension)

            audio_file.save(str(audio_path))

            if audio_path.stat().st_size == 0:
                return jsonify({
                    "success": False,
                    "error": "Audio file is empty."
                }), 400

            logging.info("Transcription started")

            result = service.transcribe(audio_path, language=language)

            processing_time = time.perf_counter() - start_time

            logging.info(
                "Transcription completed in %.2f seconds",
                processing_time
            )

            return jsonify({
                "success": True,
                **result,
                "processing_time": round(processing_time, 3)
            })

    except Exception:

        logging.exception("Transcription failed")

        return jsonify({
            "success": False,
            "error": "Transcription failed."
        }), 500

    finally:

        model_lock.release()

# ---------------------------------------------------------
# File size error
# ---------------------------------------------------------

@app.errorhandler(413)
def file_too_large(error):

    return jsonify({
        "success": False,
        "error": "Request exceeds 100 MB."
    }), 413

# ---------------------------------------------------------
# Run server
# ---------------------------------------------------------

if __name__ == "__main__":

    print(f"Server running on port {PORT}")

    serve(
        app,
        host=HOST,
        port=PORT,
        threads=4,
        max_request_body_size=MAX_FILE_SIZE
    )
