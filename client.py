
import os
import sys
import requests
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

# Server settings
BASE_URL = "http://2.179.186.158:5000"
API_KEY = "2fa075bacb892402d403e7be49ccb552f0be9d5d7fcac9de89191d9b6a18f3be"

# Audio file
BASE_DIR = Path(__file__).resolve().parent
audio_path = BASE_DIR / "voice000.m4a"

# Request headers
headers = {
    "X-API-Key": API_KEY
}

try:

    with open(audio_path, "rb") as audio_file:

        response = requests.post(
            f"{BASE_URL}/api/transcribe",
            headers=headers,
            files={"file": audio_file},
            data={"language": "fa"},
            timeout=(10, 1800)
        )

    print("Status code:", response.status_code)

    if response.ok:

        result = response.json()

        print("Transcribed text:")
        print(result["text"])

        print("Audio duration:")
        print(result["duration"])

        print("Processing time:")
        print(result["processing_time"])

    else:

        print("Error:")
        print(response.text)

except requests.exceptions.RequestException as e:

    print("Connection error:", e)
