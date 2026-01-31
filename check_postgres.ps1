# Check PostgreSQL Status Script
Write-Host "Checking PostgreSQL status..." -ForegroundColor Cyan
Write-Host ""

# Check if PostgreSQL service is running
$services = Get-Service | Where-Object { $_.Name -like "postgresql*" }

if ($services) {
    foreach ($service in $services) {
        if ($service.Status -eq "Running") {
            Write-Host "[OK] PostgreSQL service '$($service.Name)' is running" -ForegroundColor Green
        } else {
            Write-Host "[STOPPED] PostgreSQL service '$($service.Name)' is not running" -ForegroundColor Yellow
            Write-Host "  To start it, run as Administrator:" -ForegroundColor Yellow
            Write-Host "    Start-Service $($service.Name)" -ForegroundColor Yellow
        }
    }
} else {
    Write-Host "[NOT FOUND] PostgreSQL service not found" -ForegroundColor Red
    Write-Host "  Please check if PostgreSQL is installed" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "Checking psql command..." -ForegroundColor Cyan

# Check if psql is available
$psqlPath = Get-Command psql -ErrorAction SilentlyContinue
if ($psqlPath) {
    Write-Host "[OK] psql command found at: $($psqlPath.Source)" -ForegroundColor Green
    Write-Host "  Version: " -NoNewline
    & psql --version 2>&1 | Select-Object -First 1
} else {
    Write-Host "[WARNING] psql command not found in PATH" -ForegroundColor Yellow
    Write-Host "  Add PostgreSQL bin directory to PATH" -ForegroundColor Yellow
    Write-Host "  Typical location: C:\Program Files\PostgreSQL\XX\bin" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "Checking database connection..." -ForegroundColor Cyan

# Try to connect (this will prompt for password)
try {
    $env:PGPASSWORD = "postgres"  # Try default password
    $result = & psql -U postgres -d code_review_bot -c "SELECT 1;" 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "[OK] Database 'code_review_bot' exists and is accessible" -ForegroundColor Green
    } else {
        Write-Host "[INFO] Could not verify database connection" -ForegroundColor Yellow
        Write-Host "  This might be normal if password is different" -ForegroundColor Yellow
    }
} catch {
    Write-Host "[INFO] Could not test connection (this is OK)" -ForegroundColor Yellow
} finally {
    Remove-Item Env:\PGPASSWORD -ErrorAction SilentlyContinue
}

Write-Host ""
Write-Host "Done!" -ForegroundColor Green
