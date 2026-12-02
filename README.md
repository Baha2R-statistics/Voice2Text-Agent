# Voice2Text-Agent

Shared offline transcription engine (`transcription_service.py`), HTTP adapter (`app.py`), and local test runner (`test_voice_transcriptiption.py`).

## Windows setup / smoke tests

Keep the working Python environment and model cache. The default cache is `D:\Mohammad\Output`. Set `$env:VOICE_MODEL_PATH` if another cache is used. Before changing dependencies record `python -m pip freeze > requirements.local.txt` and compare the installed versions to requirements.txt. Do not reinstall a working environment unnecessarily.

```powershell
python test_voice_transcriptiption.py
# Or specify a file:
python test_voice_transcriptiption.py "D:\audio\sample.m4a" --language fa
$env:VOICE_API_KEY = "YOUR_KEY"
python app.py
```

In another PowerShell terminal:

```powershell
curl.exe -H "X-API-Key: YOUR_KEY" http://127.0.0.1:5000/api/health
curl.exe -H "X-API-Key: YOUR_KEY" -F "file=@voice000.m4a" -F "language=fa" http://127.0.0.1:5000/api/transcribe
```

POST contract, errors and concurrency behavior remain unchanged. The local test prints normalized segments and timing. For algorithm updates edit the shared service, test locally, commit to a development branch, merge after testing, then stop the server after active requests finish, pull the approved revision and restart. Keep secrets and private recordings out of Git; ignore rules do not remove previously tracked data. Use HTTPS or VPN for sensitive files and rotate exposed keys. The service processes one inference at a time; no automatic deployment or queue is provided.
