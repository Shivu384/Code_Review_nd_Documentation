# Local PostgreSQL Setup Helper Script
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Local PostgreSQL Setup Helper" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Find PostgreSQL installation
$psqlPath = $null
$possiblePaths = @(
    "C:\Program Files\PostgreSQL\18\bin\psql.exe",
    "C:\Program Files\PostgreSQL\17\bin\psql.exe",
    "C:\Program Files\PostgreSQL\16\bin\psql.exe",
    "C:\Program Files\PostgreSQL\15\bin\psql.exe",
    "C:\Program Files\PostgreSQL\14\bin\psql.exe",
    "C:\Program Files\PostgreSQL\13\bin\psql.exe"
)

# Try to find psql
$psqlCommand = Get-Command psql -ErrorAction SilentlyContinue
if ($psqlCommand) {
    $psqlPath = $psqlCommand.Source
    Write-Host "[OK] Found psql at: $psqlPath" -ForegroundColor Green
} else {
    # Try common installation paths
    foreach ($path in $possiblePaths) {
        if (Test-Path $path) {
            $psqlPath = $path
            Write-Host "[OK] Found psql at: $psqlPath" -ForegroundColor Green
            break
        }
    }
    
    # Search Program Files
    if (-not $psqlPath) {
        $pgDirs = Get-ChildItem "C:\Program Files\PostgreSQL" -ErrorAction SilentlyContinue | Sort-Object Name -Descending
        foreach ($pgDir in $pgDirs) {
            $testPath = Join-Path $pgDir.FullName "bin\psql.exe"
            if (Test-Path $testPath) {
                $psqlPath = $testPath
                Write-Host "[OK] Found psql at: $psqlPath" -ForegroundColor Green
                break
            }
        }
    }
}

if (-not $psqlPath) {
    Write-Host "[ERROR] psql command not found." -ForegroundColor Red
    Write-Host ""
    Write-Host "Please either:" -ForegroundColor Yellow
    Write-Host "  1. Add PostgreSQL bin to PATH:" -ForegroundColor Yellow
    Write-Host "     C:\Program Files\PostgreSQL\18\bin" -ForegroundColor White
    Write-Host "  2. Or use pgAdmin to create the database manually:" -ForegroundColor Yellow
    Write-Host "     CREATE DATABASE code_review_bot;" -ForegroundColor White
    Write-Host ""
    Write-Host "You can also create the database using Python:" -ForegroundColor Yellow
    Write-Host "  python -c \"import asyncpg; import asyncio; asyncio.run(asyncpg.connect('postgresql://postgres:YOUR_PASSWORD@localhost:5432/postgres').execute('CREATE DATABASE code_review_bot'))\"" -ForegroundColor White
    Write-Host ""
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host ""
Write-Host "Step 1: Creating database 'code_review_bot'..." -ForegroundColor Cyan
Write-Host ""

# Get PostgreSQL password
$password = Read-Host "Enter PostgreSQL password for user 'postgres' (or press Enter for default 'postgres')"
if ([string]::IsNullOrWhiteSpace($password)) {
    $password = "postgres"
}

$env:PGPASSWORD = $password

# Check if database exists
Write-Host "Checking if database exists..." -ForegroundColor Yellow
$checkDb = & $psqlPath -U postgres -t -c "SELECT 1 FROM pg_database WHERE datname='code_review_bot';" 2>&1
if ($LASTEXITCODE -eq 0 -and ($checkDb -match "1" -or $checkDb.Trim() -eq "1")) {
    Write-Host "[OK] Database 'code_review_bot' already exists." -ForegroundColor Green
} else {
    Write-Host "Creating database 'code_review_bot'..." -ForegroundColor Yellow
    $createDb = & $psqlPath -U postgres -c "CREATE DATABASE code_review_bot;" 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "[OK] Database created successfully!" -ForegroundColor Green
    } else {
        Write-Host "[ERROR] Failed to create database." -ForegroundColor Red
        if ($createDb) {
            Write-Host "Error output: $createDb" -ForegroundColor Red
        }
        Write-Host ""
        Write-Host "Please check:" -ForegroundColor Yellow
        Write-Host "  1. PostgreSQL is running" -ForegroundColor Yellow
        Write-Host "  2. Password is correct" -ForegroundColor Yellow
        Write-Host "  3. You can create it manually using pgAdmin:" -ForegroundColor Yellow
        Write-Host "     CREATE DATABASE code_review_bot;" -ForegroundColor White
        Remove-Item Env:\PGPASSWORD -ErrorAction SilentlyContinue
        Read-Host "Press Enter to exit"
        exit 1
    }
}

Write-Host ""
Write-Host "Step 2: Verifying database connection..." -ForegroundColor Cyan
Write-Host ""

# Test connection with Python
Write-Host "Testing connection with Python..." -ForegroundColor Yellow
$testConnection = python -c "import asyncpg; import asyncio; import sys; asyncio.run(asyncpg.connect('postgresql://postgres:$password@localhost:5432/code_review_bot'))" 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "[WARNING] Could not verify connection with provided password." -ForegroundColor Yellow
    Write-Host "Please update your .env file with the correct PostgreSQL password." -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Update line 8 in .env file:" -ForegroundColor Cyan
    Write-Host "  DATABASE_URL=postgresql+asyncpg://postgres:$password@localhost:5432/code_review_bot" -ForegroundColor White
    Write-Host ""
} else {
    Write-Host "[OK] Connection verified successfully!" -ForegroundColor Green
}

Write-Host ""
Write-Host "Step 3: Running database migrations..." -ForegroundColor Cyan
Write-Host ""

# Run migrations
& alembic upgrade head
if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Green
    Write-Host "Setup complete!" -ForegroundColor Green
    Write-Host "========================================" -ForegroundColor Green
    Write-Host ""
    Write-Host "You can now run: python run.py" -ForegroundColor Cyan
} else {
    Write-Host ""
    Write-Host "[ERROR] Migration failed. Please check:" -ForegroundColor Red
    Write-Host "  1. PostgreSQL is running" -ForegroundColor Yellow
    Write-Host "  2. Database 'code_review_bot' exists" -ForegroundColor Yellow
    Write-Host "  3. Password in .env file is correct" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "You can manually run migrations with:" -ForegroundColor Yellow
    Write-Host "  alembic upgrade head" -ForegroundColor White
}

Remove-Item Env:\PGPASSWORD -ErrorAction SilentlyContinue
Write-Host ""
Read-Host "Press Enter to exit"
