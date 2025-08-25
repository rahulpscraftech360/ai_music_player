@echo off
echo =========================================
echo   Multilingual AI Music Player
echo =========================================
echo.

echo [1] Activating virtual environment...
call venv\Scripts\activate

echo.
echo [2] Checking dependencies...
python -c "import groq" 2>nul
if errorlevel 1 (
    echo    Installing required packages...
    pip install -r requirements.txt
)

echo.
echo [3] Starting web server...
echo.
echo =========================================
echo   IMPORTANT: After server starts:
echo   
echo   1. Open Chrome/Edge browser
echo   2. Go to: http://localhost:5000
echo   3. DO NOT open the HTML file directly!
echo   4. Allow microphone when prompted
echo =========================================
echo.
echo Starting server now...
echo.

python src/web/app.py

echo.
echo Server stopped.
pause