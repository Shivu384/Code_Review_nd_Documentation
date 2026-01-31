@echo off
REM Startup script for Windows

echo Starting Code Review Bot...

REM Check if .env exists
if not exist .env (
    echo Warning: .env file not found. Please copy .env.example to .env and configure it.
    exit /b 1
)

REM Check if virtual environment exists
if not exist venv (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Install dependencies
echo Installing dependencies...
pip install -r requirements.txt

REM Run database migrations
echo Running database migrations...
alembic upgrade head

REM Start the application
echo Starting application...
python run.py
