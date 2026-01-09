@echo off
TITLE Thai Lottery Sheet Data Service

echo Starting the Thai Lottery Sheet Data Service...
echo This may take a few minutes the first time you run it.

REM Build and start the containers in detached mode
docker-compose up --build -d

if %errorlevel% neq 0 (
    echo.
    echo An error occurred while starting the application.
    echo Please ensure Docker Desktop is running and try again.
    pause
    exit /b %errorlevel%
)

echo.
echo The application is now running in the background.
CHOICE /C X /T 5 /D X > NUL

:CHECK_SERVICES
REM Check the status of the services
docker-compose ps -q > nul

if %errorlevel% neq 0 (
    echo.
    echo The application has not started correctly. Please check the Docker logs.
    pause
    exit /b 1
)

echo.
echo You can access the application at http://localhost:3000
echo.
echo This window will close in 10 seconds.

CHOICE /C X /T 10 /D X > NUL
