@echo off
REM Illumulus Project - Single Command Runner (Batch File)
REM This script starts both the DeepFace API service and the Streamlit frontend

echo 🚀 Starting Illumulus Project...
echo.

REM Get the script directory
set SCRIPT_DIR=%~dp0
set PROJECT_ROOT=%SCRIPT_DIR%

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python not found. Please install Python first.
    pause
    exit /b 1
)

echo ✅ Python found
echo.

REM Start DeepFace API in a new window
echo 📡 Starting DeepFace API service on port 8000...
start "DeepFace API Service" cmd /k "cd /d %PROJECT_ROOT%frontend\deepface-service && echo 🔍 DeepFace API Service && python deepface_api_server.py"

REM Wait a bit for the API to start
timeout /t 3 /nobreak >nul

REM Start Streamlit in a new window
echo 🎨 Starting Streamlit frontend...
start "Streamlit Frontend" cmd /k "cd /d %PROJECT_ROOT%frontend\ai_story_ui && echo 🎨 Streamlit Frontend && streamlit run app.py"

echo.
echo ✅ Project started!
echo.
echo Services running:
echo   • DeepFace API: http://localhost:8000
echo   • Streamlit UI: http://localhost:8501
echo.
echo Close the command windows to stop the services.
echo.
pause

