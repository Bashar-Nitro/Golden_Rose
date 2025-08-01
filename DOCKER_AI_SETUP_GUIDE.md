# 🐳 Golden Roze Docker Setup with AI Service

## Overview
This guide explains how to run the complete Golden Roze application stack using Docker, including:
- Laravel backend with MySQL database
- AI recommendation service (Flask/Python)
- Automatic database migration and seeding
- AI model loading and health checks

## 🏗️ Architecture

### Services
- **app**: Laravel application with Nginx and PHP-FPM (Port 8000)
- **ai**: Flask AI recommendation service (Port 5000)
- **mysql**: MySQL 8.0 database server (Port 3307)
- **phpmyadmin**: Web-based MySQL administration (Port 8080)

### Service Dependencies
```
app → mysql (database)
app → ai (recommendations)
ai → (standalone, loads models on startup)
phpmyadmin → mysql
```

## 🚀 Quick Start

### Prerequisites
- Docker Desktop installed
- Docker Compose installed
- At least 4GB free RAM (AI models require additional memory)
- Ports 8000, 5000, 8080, and 3307 available

### 1. Start All Services
```bash
# Windows
docker-start.bat

# Linux/Mac
chmod +x docker-start.sh
./docker-start.sh

# Manual
docker-compose up --build
```

### 2. Initialization Process
The system automatically:
1. ✅ Builds Laravel container (PHP 8.2 + Nginx)
2. ✅ Builds AI service container (Python 3.9 + Flask)
3. ✅ Starts MySQL container
4. ✅ Waits for MySQL to be ready
5. ✅ Loads AI models and artifacts
6. ✅ Waits for AI service health check
7. ✅ Configures Laravel environment
8. ✅ Runs database migrations
9. ✅ Seeds database with sample data
10. ✅ Starts all services

### 3. Access Points
- **Laravel App**: http://localhost:8000
- **AI Service**: http://localhost:5000
- **phpMyAdmin**: http://localhost:8080
- **API Base**: http://localhost:8000/api/

## 🤖 AI Service Details

### Model Architecture
The AI service includes:
- **Matrix Factorization**: Collaborative filtering for user recommendations
- **TF-IDF Vectorization**: Content-based similarity matching
- **Hybrid Approach**: Combined collaborative and content filtering
- **Trending Analysis**: Popular travel recommendations

### Required Files
```
data/
├── travels.csv
├── categories.csv
├── hotels.csv
├── restaurants.csv
├── cities.csv
└── users.csv

artifacts/
├── tensorflow_cf_model.keras
├── mappings.pkl
├── user_features.npz
├── item_features.npz
├── item_tfidf.npz
├── tfidf_vectorizer.pkl
├── trending.pkl
├── user_ohe_encoder.pkl
└── item_encoders.pkl
```

### AI Endpoints
```bash
# Health check
GET http://localhost:5000/

# General trending recommendations
GET http://localhost:5000/recommendations/general?num_recommendations=5

# User-specific recommendations
GET http://localhost:5000/recommendations/user/{user_id}?num_recommendations=5

# Similar travel recommendations
GET http://localhost:5000/recommendations/similar/{travel_id}?num_recommendations=5

# Hybrid recommendations
GET http://localhost:5000/recommendations/similar/{travel_id}/user/{user_id}?num_recommendations=5
```

### Response Format
```json
{
  "recommendations": [
    {
      "travel_id": 1,
      "name": "Damascus Heritage Tour",
      "price": 850.0,
      "category": "History",
      "city": "Damascus",
      "hotel": "Four Seasons Damascus",
      "restaurant": "Naranj Restaurant",
      "description": "Explore the ancient city...",
      "score": 0.95,
      "recommendation_type": "collaborative"
    }
  ],
  "total": 5,
  "user_id": 123,
  "request_type": "user_recommendations"
}
```

## 🔧 Laravel-AI Integration

### Environment Configuration
The Laravel app automatically configures:
```env
AI_URL=http://ai:5000
```

### AI Controller Usage
```php
// In Laravel controllers
$response = Http::timeout(30)->get(env('AI_URL') . '/recommendations/general');
$recommendations = $response->json()['recommendations'];
```

### Fallback Strategy
If AI service is unavailable:
1. Laravel logs the error
2. Returns cached recommendations
3. Falls back to database queries
4. Provides graceful degradation

## 🔍 Monitoring and Debugging

### Container Status
```bash
# Check all containers
docker-compose ps

# View logs
docker-compose logs -f

# Specific service logs
docker-compose logs app
docker-compose logs ai
docker-compose logs mysql
```

### Health Checks
```bash
# Laravel app
curl http://localhost:8000/api/health

# AI service
curl http://localhost:5000/

# Database connection
docker-compose exec app php artisan tinker
>>> DB::connection()->getPdo()
```

### AI Service Debugging
```bash
# Access AI container
docker-compose exec ai bash

# Check Python environment
python --version
pip list

# Test model loading
python -c "import tensorflow as tf; print(tf.__version__)"

# Check data files
ls -la data/
ls -la artifacts/
```

## 🛠️ Development Commands

### Container Management
```bash
# Start services
docker-compose up -d

# Stop services
docker-compose down

# Rebuild specific service
docker-compose build ai
docker-compose up -d ai

# View resource usage
docker stats
```

### Laravel Commands
```bash
# Access Laravel container
docker-compose exec app bash

# Run migrations
docker-compose exec app php artisan migrate

# Clear caches
docker-compose exec app php artisan cache:clear
docker-compose exec app php artisan config:clear

# Run seeders
docker-compose exec app php artisan db:seed
```

### AI Service Commands
```bash
# Access AI container
docker-compose exec ai bash

# Check AI service status
curl http://localhost:5000/

# Test recommendations
curl "http://localhost:5000/recommendations/general?num_recommendations=3"

# View AI logs
docker-compose logs ai --tail 50
```

## 🔧 Configuration

### Scaling AI Service
To handle more load, update docker-compose.yml:
```yaml
ai:
  # ... existing config
  deploy:
    replicas: 3
  environment:
    - WORKERS=4  # Gunicorn workers
```

### Memory Optimization
For systems with limited RAM:
```yaml
ai:
  # ... existing config
  deploy:
    resources:
      limits:
        memory: 2G
      reservations:
        memory: 1G
```

### Custom AI Configuration
Create `.env.ai` file:
```env
FLASK_ENV=production
MODEL_CACHE_SIZE=100
RECOMMENDATION_CACHE_TTL=3600
LOG_LEVEL=INFO
```

## 🚨 Troubleshooting

### Common Issues

#### AI Service Won't Start
```bash
# Check logs
docker-compose logs ai

# Common causes:
# 1. Missing data/artifacts directories
# 2. Insufficient memory
# 3. Port conflicts
# 4. Model file corruption
```

#### Laravel Can't Connect to AI
```bash
# Check network connectivity
docker-compose exec app curl http://ai:5000/

# Verify AI_URL in Laravel
docker-compose exec app php artisan config:show | grep AI_URL
```

#### Memory Issues
```bash
# Check memory usage
docker stats

# Reduce AI workers
# Edit docker-compose.yml: --workers 1
```

#### Port Conflicts
```bash
# Check port usage
netstat -tulpn | grep :5000

# Change AI port in docker-compose.yml
ports:
  - "5001:5000"  # Use port 5001 instead
```

### Performance Optimization

#### AI Service
- Increase Gunicorn workers for CPU-bound tasks
- Use Redis for recommendation caching
- Implement model warm-up strategies
- Optimize TensorFlow for production

#### Laravel Integration
- Cache AI responses in Redis
- Implement circuit breaker pattern
- Use async job queues for recommendations
- Add request rate limiting

## 📊 Production Deployment

### Security Considerations
1. Change default passwords
2. Use environment-specific secrets
3. Enable HTTPS with SSL certificates
4. Configure firewall rules
5. Implement API authentication
6. Secure AI model files

### Performance Tuning
1. Use production-grade WSGI server
2. Enable AI model caching
3. Configure load balancing
4. Optimize database queries
5. Implement CDN for static assets

### Monitoring
1. Set up application monitoring
2. Configure AI service metrics
3. Database performance monitoring
4. Container resource monitoring
5. Error tracking and alerting

## 🎯 Testing

### Integration Tests
```bash
# Test full stack
curl http://localhost:8000/api/ai/recommendations/general

# Test AI service directly
curl http://localhost:5000/recommendations/general

# Test database connectivity
docker-compose exec app php artisan migrate:status
```

### Load Testing
```bash
# Install Apache Bench
apt-get install apache2-utils

# Test AI service
ab -n 100 -c 10 http://localhost:5000/recommendations/general

# Test Laravel integration
ab -n 100 -c 10 http://localhost:8000/api/ai/recommendations/general
```

## 📚 Additional Resources

- [Docker Documentation](https://docs.docker.com/)
- [Laravel Documentation](https://laravel.com/docs)
- [Flask Documentation](https://flask.palletsprojects.com/)
- [TensorFlow Documentation](https://www.tensorflow.org/guide)

Your Golden Roze application with AI recommendations is now ready for development and production deployment! 🚀 