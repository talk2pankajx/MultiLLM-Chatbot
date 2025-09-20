@echo off
echo.
echo ===========================================
echo  Multi LLM Chatbot - Application Launcher
echo ===========================================
echo.

REM Check if Python is available
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python not found in PATH
    pause
    exit /b 1
)

echo Starting Backend API...
cd /d "%~dp0\..\backend"
start "Backend API - Port 8000" cmd /k "echo Backend API Server && echo Port: 8000 && echo Press Ctrl+C to stop && echo. && python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload"

echo Waiting for backend to initialize...
timeout /t 5 /nobreak >nul

echo Starting Frontend...
cd /d "%~dp0\..\frontend"
start "Frontend - Port 8501" cmd /k "echo Streamlit Frontend && echo Port: 8501 && echo Press Ctrl+C to stop && echo. && streamlit run app.py --server.port 8501"

echo.
echo ============================================
echo  Application Started Successfully!
echo ============================================
echo.
echo Frontend:     http://localhost:8501
echo Backend API:  http://localhost:8000
echo API Docs:     http://localhost:8000/docs
echo.
echo To stop: Close the opened command windows
echo.

REM Wait a bit then open browser
timeout /t 3 /nobreak >nul
echo Opening applications in browser...
start "" "http://localhost:8501"
timeout /t 1 /nobreak >nul
start "" "http://localhost:8000/docs"

echo.
echo Press any key to exit this launcher...
pause >nul