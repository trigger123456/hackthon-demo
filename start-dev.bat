@echo off
setlocal

set "PROJECT_ROOT=%~dp0"
set "BACKEND_DIR=%PROJECT_ROOT%backend"
set "FRONTEND_DIR=%PROJECT_ROOT%frontend"
set "DASHSCOPE_KEY_CSV=D:\Downloads\默认业务空间-apiKey-6163382.csv"

if not exist "%BACKEND_DIR%\.venv\Scripts\python.exe" (
  echo [SceneMind] Missing backend virtual environment.
  echo Run: cd /d "%BACKEND_DIR%" ^&^& python -m venv .venv ^&^& .venv\Scripts\activate ^&^& pip install -r requirements.txt
  pause
  exit /b 1
)

if not exist "%FRONTEND_DIR%\node_modules" (
  echo [SceneMind] Missing frontend dependencies.
  echo Run: cd /d "%FRONTEND_DIR%" ^&^& npm install
  pause
  exit /b 1
)

echo [SceneMind] Starting backend on http://localhost:8010
start "SceneMind Backend" cmd /k "cd /d "%BACKEND_DIR%" && set SCENEMIND_DASHSCOPE_KEY_CSV=%DASHSCOPE_KEY_CSV%&& set SCENEMIND_ASR_MODEL=fun-asr-mtl&& set SCENEMIND_ENABLE_WHISPER=1&& set SCENEMIND_WHISPER_MODEL=base&& set SCENEMIND_WHISPER_LANGUAGE=zh&& set SCENEMIND_WHISPER_DEVICE=cpu&& set SCENEMIND_WHISPER_COMPUTE_TYPE=int8&& .venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8010"

echo [SceneMind] Starting frontend on http://localhost:5173
start "SceneMind Frontend" cmd /k "cd /d "%FRONTEND_DIR%" && set VITE_API_BASE=http://localhost:8010&& npm.cmd run dev"

timeout /t 3 /nobreak >nul
start "" "http://localhost:5173"

endlocal
