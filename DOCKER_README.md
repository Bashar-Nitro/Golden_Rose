# 🐳 Golden Roze Docker Setup

## Quick Start

### Windows Users
```bash
# Double-click or run:
docker-start.bat
```

### Linux/Mac Users  
```bash
# Make executable and run:
chmod +x docker-start.sh
./docker-start.sh
```

### Manual Start
```bash
# Build and start all services
docker-compose up --build

# Or run in background
docker-compose up --build -d
```

## 🌐 Access Points

- **Application**: http://localhost:8000
- **AI Service**: http://localhost:5000
- **phpMyAdmin**: http://localhost:8080  
- **API Base**: http://localhost:8000/api/

## 👤 Default Credentials

### Admin Account
- **Email**: admin@goldenroze.com
- **Password**: admin123

### Database
- **Host**: localhost
- **Port**: 3307
- **Database**: goldenroze
- **Username**: root
- **Password**: goldenroze123

## 🚀 What Happens on First Run

1. ✅ Builds Laravel Docker image with PHP 8.2 + Nginx
2. ✅ Builds AI service with Python 3.9 + Flask
3. ✅ Starts MySQL 8.0 container
4. ✅ Waits for database to be ready
5. ✅ Waits for AI service to be ready
6. ✅ Creates and configures .env file
7. ✅ Generates Laravel application key
8. ✅ Runs all database migrations
9. ✅ Seeds database with sample data
10. ✅ Sets proper file permissions
11. ✅ Starts web server

## 📊 Sample Data Included

- **Cities**: Damascus, Aleppo, Homs, Latakia, etc.
- **Categories**: Adventure, History, Culture, Beach, etc.
- **Featured Travels**: Damascus Heritage Tour, Aleppo Cultural Journey, etc.

## 🤖 AI Service Features

- **General Recommendations**: Trending travel packages
- **User Recommendations**: Personalized suggestions based on user behavior
- **Similar Recommendations**: Content-based recommendations
- **Hybrid Recommendations**: Combined collaborative and content-based filtering

### AI Endpoints
- `GET /` - Health check
- `GET /recommendations/general` - Get trending recommendations
- `GET /recommendations/user/{user_id}` - Get personalized recommendations
- `GET /recommendations/similar/{travel_id}` - Get similar travel recommendations
- `GET /recommendations/similar/{travel_id}/user/{user_id}` - Get hybrid recommendations

## 🔧 Common Commands

```bash
# View logs
docker-compose logs -f

# Stop containers  
docker-compose down

# Restart services
docker-compose restart

# Access Laravel container
docker-compose exec app bash

# Access AI container
docker-compose exec ai bash

# Check AI service health
curl http://localhost:5000/
```

## 🧪 Test Your Setup

```bash
# Test API endpoints
curl http://localhost:8000/api/categories
curl http://localhost:8000/api/travels

# Test AI service
curl http://localhost:5000/
curl http://localhost:5000/recommendations/general

# Test AI integration
curl http://localhost:8000/api/ai/recommendations/general
```

## 📖 Full Documentation

For complete documentation, see:
- `DOCKER_SETUP_GUIDE.md` - Comprehensive Docker guide
- `DATA_IMPORT_GUIDE.md` - Database and seeding details

## 🎯 Ready to Use!

Your Golden Roze application is now fully containerized with AI recommendations and ready for development! 