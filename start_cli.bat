@echo off
echo Starting Multilingual AI Music Player CLI...
echo.
echo Activating virtual environment...
call venv\Scripts\activate

echo.
echo Checking dependencies...
python -c "import groq" 2>nul
if errorlevel 1 (
    echo Installing required packages...
    pip install -r requirements.txt
)

echo.
echo Starting CLI interface...
echo.
python src/main.py
pause