@echo off
echo Starting PostgreSQL and Redis services...
echo.

REM Check if Docker is running
docker ps >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Docker is not running!
    echo Please start Docker Desktop and try again.
    pause
    exit /b 1
)

echo Starting services with Docker Compose...
docker-compose up -d postgres redis

echo.
echo Waiting for services to be healthy...
timeout /t 5 /nobreak >nul

REM Check if services are running
docker-compose ps

echo.
echo Services started! You can now run: python run.py
echo.
echo To stop services, run: docker-compose down
pause
