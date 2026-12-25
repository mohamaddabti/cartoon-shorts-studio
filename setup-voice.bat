@echo off
REM Adds the AI voices (about 6 GB with the voice model). Best with an NVIDIA graphics card.
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (echo Run setup.bat first. & exit /b 1)
.venv\Scripts\python.exe -m pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu128 || exit /b 1
.venv\Scripts\python.exe -m pip install -r requirements-voice.txt || exit /b 1
.venv\Scripts\python.exe -m pip install chatterbox-tts==0.1.7 --no-deps || exit /b 1
.venv\Scripts\python.exe -c "import torch; print('PyTorch', torch.__version__, '- NVIDIA card found:', torch.cuda.is_available())"
