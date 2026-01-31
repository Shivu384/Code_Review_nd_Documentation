# Cleanup script to remove temporary/random files
Write-Host "Cleaning up temporary files..." -ForegroundColor Yellow

# List of legitimate files to keep
$legitFiles = @(
    '.env', '.gitignore', 'alembic.ini', 'ARCHITECTURE.md', 'config.py', 
    'docker-compose.yml', 'Dockerfile', 'env.example', 'github_app_private_key.pem', 
    'IMPLEMENTATION_STATUS.md', 'pyproject.toml', 'README.md', 'requirements.txt', 
    'run.py', 'SETUP.md', 'start.bat', 'start.sh', 'test_credentials.py',
    'cleanup_temp_files.ps1', 'cleanup_files.ps1', 'start_services.bat'
)

# Get all files
$allFiles = Get-ChildItem -File -ErrorAction SilentlyContinue

# Find files to delete: random 8-9 character alphanumeric files with no extension
$filesToDelete = @()
foreach ($file in $allFiles) {
    $name = $file.Name
    $ext = $file.Extension
    
    # Skip legitimate files
    if ($legitFiles -contains $name) {
        continue
    }
    
    # Skip files with legitimate extensions
    if ($ext -in @('.md', '.py', '.yml', '.yaml', '.toml', '.txt', '.bat', '.sh', '.pem', '.ini', '.dockerfile', '.ps1')) {
        continue
    }
    
    # Skip hidden files
    if ($name.StartsWith('.')) {
        continue
    }
    
    # Match random pattern: 8-9 alphanumeric/underscore characters, no extension
    if ($ext -eq '' -and ($name -match '^[a-z0-9_]{8,9}$' -or $name -match '^_[a-z0-9]{7,8}$')) {
        $filesToDelete += $file
    }
}

$count = $filesToDelete.Count
if ($count -gt 0) {
    Write-Host "Found $count temporary files to delete:" -ForegroundColor Yellow
    $filesToDelete | ForEach-Object { Write-Host "  - $($_.Name)" }
    Write-Host ""
    $confirm = Read-Host "Delete these files? (y/N)"
    if ($confirm -eq 'y' -or $confirm -eq 'Y') {
        $deleted = 0
        $filesToDelete | ForEach-Object {
            try {
                Remove-Item $_.FullName -Force -ErrorAction Stop
                $deleted++
            } catch {
                Write-Host "  Failed to delete: $($_.Name)" -ForegroundColor Red
            }
        }
        Write-Host "Cleanup complete! Removed $deleted files." -ForegroundColor Green
    } else {
        Write-Host "Cancelled." -ForegroundColor Yellow
    }
} else {
    Write-Host "No temporary files found. Directory is clean!" -ForegroundColor Green
}
