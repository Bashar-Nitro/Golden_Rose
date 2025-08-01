#!/bin/bash

echo "🐳 Golden Roze Docker Quick Start"
echo "================================="

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    echo "Visit: https://docs.docker.com/get-docker/"
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    echo "Visit: https://docs.docker.com/compose/install/"
    exit 1
fi

echo "✅ Docker and Docker Compose are installed"

# Check if ports are available
echo "🔍 Checking port availability..."

check_port() {
    local port=$1
    local service=$2
    if lsof -Pi :$port -sTCP:LISTEN -t >/dev/null 2>&1; then
        echo "❌ Port $port is already in use (needed for $service)"
        echo "Please stop the service using port $port or modify docker-compose.yml"
        return 1
    else
        echo "✅ Port $port is available ($service)"
        return 0
    fi
}

ports_available=true
check_port 8000 "Laravel App" || ports_available=false
check_port 5000 "AI Service" || ports_available=false
check_port 8080 "phpMyAdmin" || ports_available=false
check_port 3307 "MySQL" || ports_available=false

if [ "$ports_available" = false ]; then
    echo ""
    echo "💡 To use different ports, edit docker-compose.yml:"
    echo "   - Change '8000:80' to '8001:80' for Laravel"
    echo "   - Change '5000:5000' to '5001:5000' for AI Service"
    echo "   - Change '8080:80' to '8081:80' for phpMyAdmin"
    echo "   - Change '3307:3306' to '3308:3306' for MySQL"
    exit 1
fi

echo ""
echo "🚀 Starting Golden Roze with Docker..."
echo ""

# Build and start containers
echo "📦 Building and starting containers..."
docker-compose up --build -d

# Wait for containers to be ready
echo "⏳ Waiting for containers to be ready..."
sleep 15

# Check container status
echo "📊 Container Status:"
docker-compose ps

echo ""
echo "🎉 Golden Roze is starting up!"
echo ""
echo "📱 Access URLs:"
echo "   Application:  http://localhost:8000"
echo "   AI Service:   http://localhost:5000"
echo "   phpMyAdmin:   http://localhost:8080"
echo "   API Docs:     Check DOCKER_SETUP_GUIDE.md"
echo ""
echo "👤 Admin Account:"
echo "   Email:        admin@goldenroze.com"
echo "   Password:     admin123"
echo ""
echo "🗄️ Database Credentials:"
echo "   Host:         localhost"
echo "   Port:         3307"
echo "   Database:     goldenroze"
echo "   Username:     root"
echo "   Password:     goldenroze123"
echo ""
echo "🤖 AI Service Features:"
echo "   - General recommendations"
echo "   - Personalized user recommendations"
echo "   - Similar travel suggestions"
echo "   - Hybrid recommendations"
echo ""
echo "📋 Useful Commands:"
echo "   View logs:    docker-compose logs -f"
echo "   Stop:         docker-compose down"
echo "   Restart:      docker-compose restart"
echo "   Shell access: docker-compose exec app bash"
echo "   AI shell:     docker-compose exec ai bash"
echo ""
echo "⏳ Please wait 2-3 minutes for the application to fully initialize..."
echo "   The first run includes database migration, seeding, and AI model loading."
echo ""
echo "🔍 Check status: docker-compose logs app"
echo "🤖 Check AI:     docker-compose logs ai" 