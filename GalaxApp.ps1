# GalaxApp.ps1 - Start script for Galaxium Travels

$rootDir = $PSScriptRoot

Write-Host "====================================================" -ForegroundColor Cyan
Write-Host "Starting Galaxium Travels Application" -ForegroundColor Cyan
Write-Host "====================================================" -ForegroundColor Cyan

# 1. Start Backend Server
Write-Host "Starting Backend Server on http://localhost:8080..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", "Set-Location '$rootDir\booking_system_backend'; Write-Host 'Galaxium Backend Server' -ForegroundColor Cyan; & '.\.venv\Scripts\python.exe' server.py"

# Brief pause for backend initialization
Start-Sleep -Seconds 2

# 2. Start Frontend Dev Server
Write-Host "Starting Frontend Dev Server on http://localhost:5173..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", "Set-Location '$rootDir\booking_system_frontend'; Write-Host 'Galaxium Frontend Server' -ForegroundColor Cyan; npm run dev"

# Brief pause for frontend initialization
Start-Sleep -Seconds 3

# 3. Open Firefox in a new window
Write-Host "Opening Galaxium Travels in a new Firefox window..." -ForegroundColor Green
try {
    Start-Process "firefox" -ArgumentList "-new-window", "http://localhost:5173"
} catch {
    Write-Warning "Could not launch 'firefox' directly. Trying default browser launcher..."
    Start-Process "http://localhost:5173"
}

Write-Host "====================================================" -ForegroundColor Cyan
Write-Host "Galaxium Travels is running!" -ForegroundColor Green
Write-Host "====================================================" -ForegroundColor Cyan
