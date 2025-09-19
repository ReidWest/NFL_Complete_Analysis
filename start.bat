@echo off
echo Starting NFL Complete Analysis API...
echo.

REM Activate virtual environment
call venv\Scripts\activate

REM Install dependencies if needed
echo Installing/updating dependencies...
pip install -r requirements.txt

echo.
echo Starting API server...
echo API will be available at: http://localhost:8000
echo Documentation at: http://localhost:8000/docs
echo.

REM Start the application
python main.py

pause