@echo off
echo 🐳 Golden Roze Docker Quick Start
echo =================================

REM Check if Docker is installed
docker --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Docker is not installed. Please install Docker Desktop first.
    echo Visit: https://docs.docker.com/desktop/windows/
    pause
    exit /b 1
)

REM Check if Docker Compose is installed
docker-compose --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Docker Compose is not installed. Please install Docker Desktop first.
    echo Visit: https://docs.docker.com/desktop/windows/
    pause
    exit /b 1
)

echo ✅ Docker and Docker Compose are installed

echo.
echo 🚀 Starting Golden Roze with Docker...
echo.

REM Build and start containers
echo 📦 Building and starting containers...
docker-compose up --build -d

REM Wait for containers to be ready
echo ⏳ Waiting for containers to be ready...
timeout /t 15 /nobreak >nul

REM Check container status
echo 📊 Container Status:
docker-compose ps

echo.
echo 🎉 Golden Roze is starting up!
echo.
echo 📱 Access URLs:
echo    Application:  http://localhost:8000
echo    AI Service:   http://localhost:5000
echo    phpMyAdmin:   http://localhost:8080
echo    API Docs:     Check DOCKER_SETUP_GUIDE.md
echo.
echo 👤 Admin Account:
echo    Email:        admin@goldenroze.com
echo    Password:     admin123
echo.
echo 🗄️ Database Credentials:
echo    Host:         localhost
echo    Port:         3307
echo    Database:     goldenroze
echo    Username:     root
echo    Password:     goldenroze123
echo.
echo 🤖 AI Service Features:
echo    - General recommendations
echo    - Personalized user recommendations
echo    - Similar travel suggestions
echo    - Hybrid recommendations
echo.
echo 📋 Useful Commands:
echo    View logs:    docker-compose logs -f
echo    Stop:         docker-compose down
echo    Restart:      docker-compose restart
echo    Shell access: docker-compose exec app bash
echo    AI shell:     docker-compose exec ai bash
echo.
echo ⏳ Please wait 2-3 minutes for the application to fully initialize...
echo    The first run includes database migration, seeding, and AI model loading.
echo.
echo 🔍 Check status: docker-compose logs app
echo 🤖 Check AI:     docker-compose logs ai
echo.
pause 