@echo off
echo ========================================
echo Local PostgreSQL Setup Helper
echo ========================================
echo.

REM Check if psql is available
where psql >nul 2>&1
if %errorlevel% neq 0 (
    echo WARNING: psql command not found in PATH.
    echo Please add PostgreSQL bin directory to your PATH, or use pgAdmin instead.
    echo.
    echo Typical location: C:\Program Files\PostgreSQL\XX\bin
    echo.
    pause
    exit /b 1
)

echo Step 1: Checking PostgreSQL connection...
echo.

REM Try to connect and create database
echo Attempting to create database 'code_review_bot'...
echo (You will be prompted for the postgres user password)
echo.

psql -U postgres -c "SELECT 1 FROM pg_database WHERE datname='code_review_bot'" | findstr /C:"1" >nul
if %errorlevel% equ 0 (
    echo Database 'code_review_bot' already exists.
) else (
    echo Creating database 'code_review_bot'...
    psql -U postgres -c "CREATE DATABASE code_review_bot;"
    if %errorlevel% equ 0 (
        echo Database created successfully!
    ) else (
        echo Failed to create database. Please check your PostgreSQL password.
        echo.
        echo You can create it manually using pgAdmin or psql:
        echo   CREATE DATABASE code_review_bot;
        pause
        exit /b 1
    )
)

echo.
echo Step 2: Verifying database connection...
echo.

python -c "import asyncpg; import asyncio; asyncio.run(asyncpg.connect('postgresql://postgres:postgres@localhost:5432/code_review_bot'))" 2>nul
if %errorlevel% neq 0 (
    echo WARNING: Could not verify connection with default password.
    echo Please update your .env file with the correct PostgreSQL password.
    echo.
    echo Current DATABASE_URL format:
    echo   postgresql+asyncpg://postgres:YOUR_PASSWORD@localhost:5432/code_review_bot
    echo.
) else (
    echo Connection verified successfully!
)

echo.
echo Step 3: Running database migrations...
echo.

alembic upgrade head
if %errorlevel% equ 0 (
    echo.
    echo ========================================
    echo Setup complete!
    echo ========================================
    echo.
    echo You can now run: python run.py
) else (
    echo.
    echo Migration failed. Please check:
    echo 1. PostgreSQL is running
    echo 2. Database 'code_review_bot' exists
    echo 3. Password in .env file is correct
)

echo.
pause
