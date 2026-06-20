@echo off
title LMS - Docker Start
cd /d "%~dp0"

if not exist ".env" (
  echo Creating .env from .env.example ...
  copy .env.example .env >nul
)

echo Starting LMS with Docker...
echo First run may take 10-15 minutes. Please wait.
echo.
docker compose up -d --build

if %ERRORLEVEL% NEQ 0 (
  echo.
  echo Failed. Is Docker Desktop installed and running?
  pause
  exit /b 1
)

echo.
echo ========================================
echo   LMS is starting!
echo   Website:  http://localhost:5173
echo   Login:    learner1@lms.local / learner1234
echo ========================================
echo.
echo To view logs: docker compose logs -f
echo To stop:      docker compose down
echo.
start http://localhost:5173
pause
