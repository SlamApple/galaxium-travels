@echo off
setlocal
echo ====================================================
echo Starting Galaxium Travels Application
echo ====================================================

set ROOT_DIR=%~dp0

echo Starting Backend Server on http://localhost:8080 ...
start "Galaxium Backend" cmd /k "cd /d %ROOT_DIR%booking_system_backend && .venv\Scripts\python.exe server.py"

echo Waiting for backend to initialize...
timeout /t 2 /nobreak >nul

echo Starting Frontend Dev Server on http://localhost:5173 ...
start "Galaxium Frontend" cmd /k "cd /d %ROOT_DIR%booking_system_frontend && npm run dev"

echo Waiting for frontend to initialize...
timeout /t 3 /nobreak >nul

echo Opening Galaxium Travels in a new Firefox window...
start firefox -new-window http://localhost:5173

echo ====================================================
echo Galaxium Travels is running!
echo ====================================================
