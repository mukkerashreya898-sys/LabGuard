@echo off
cd /d "%~dp0"

start "LabGuard Backend" cmd /k ""%~dp0start_backend.bat""

start "LabGuard Frontend" cmd /k ""%~dp0start_frontend.bat""

timeout /t 5 /nobreak >nul

start "" "http://localhost:5500/Login.html"

exit