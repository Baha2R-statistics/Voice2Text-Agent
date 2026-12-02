"""Shared offline speech-to-text engine. No model is loaded on import."""
import os
from pathlib import Path

os.environ['HF_HUB_OFFLINE'] = '1'
os.environ['HF_HUB_DISABLE_SYMLINKS_WARNING'] = '1'

from faster_whisper import WhisperModel

MODEL_NAME = os.getenv('VOICE_MODEL_NAME', 'large-v3')
MODEL_PATH = os.getenv('VOICE_MODEL_PATH', r'D:\Mohammad\Output')
DEVICE = 'cpu'
COMPUTE_TYPE = 'int8'
DEFAULT_LANGUAGE = 'fa'


class TranscriptionService:
    def __init__(self):
        self.model = WhisperModel(
            MODEL_NAME, device=DEVICE, compute_type=COMPUTE_TYPE,
            download_root=MODEL_PATH, local_files_only=True
        )

    def transcribe(self, audio_path, language=DEFAULT_LANGUAGE):
        """Return the same text and segment fields as the original API.

        The caller is responsible for serializing concurrent calls.
        """
        path = Path(audio_path)
        if not path.is_file():
            raise FileNotFoundError(f'Audio file not found: {path}')
        # Add future audio preprocessing here.
        segments, info = self.model.transcribe(
            str(path), language=None if language == 'auto' else language,
            beam_size=5, repetition_penalty=1.1
        )
        segment_list = []
        for s in segments:
            # Add future text postprocessing here.
            text = s.text.strip()
            segment_list.append({
                'id': s.id, 'start': round(s.start, 3),
                'end': round(s.end, 3), 'text': text
            })
        return {
            'model': MODEL_NAME,
            'language': info.language,
            'duration': round(info.duration, 3),
            'text': ' '.join(s['text'] for s in segment_list),
            'segments': segment_list
        }
