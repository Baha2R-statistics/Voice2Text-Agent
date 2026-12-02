import sys
import argparse
import time
from pathlib import Path
from transcription_service import TranscriptionService, DEFAULT_LANGUAGE


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description='Test shared transcription engine locally')
    parser.add_argument('audio', nargs='?', type=Path,
                        default=Path(__file__).resolve().parent / 'voice000.m4a')
    parser.add_argument('--language', choices=['fa', 'en', 'auto'], default=DEFAULT_LANGUAGE)
    args = parser.parse_args()
    if not args.audio.is_file():
        raise FileNotFoundError(f'Audio file not found: {args.audio}')
    service = TranscriptionService()
    print('Model loaded OK')
    start = time.perf_counter()
    result = service.transcribe(args.audio, args.language)
    for segment in result['segments']:
        print(segment['text'])
    print(f"Audio duration: {result['duration']} s")
    print(f"Processing time: {time.perf_counter() - start:.3f} s")
    print('Transcription completed.')


if __name__ == '__main__':
    main()
