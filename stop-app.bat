@echo off
TITLE Thai Lottery Sheet Data Service

echo Stopping the Thai Lottery Sheet Data Service...

REM Stop and remove containers, networks, and volumes
docker-compose down

if %errorlevel% neq 0 (
    echo.
    echo An error occurred while stopping the application.
    echo Please ensure Docker Desktop is running and try again.
    pause
    exit /b %errorlevel%
)

echo.
echo The application has been stopped successfully.
echo.
echo This window will close in 5 seconds.

CHOICE /C X /T 5 /D X > NUL
