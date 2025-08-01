# Golden Roze Docker Setup Guide

## Overview
This guide explains how to run the Golden Roze Laravel application using Docker with MySQL database. The setup includes automatic database migration and seeding on first run.

## 🐳 Docker Architecture

### Services
- **app**: Laravel application with Nginx and PHP-FPM
- **mysql**: MySQL 8.0 database server
- **phpmyadmin**: Web-based MySQL administration tool

### Ports
- **8000**: Laravel application (http://localhost:8000)
- **8080**: phpMyAdmin (http://localhost:8080)
- **3307**: MySQL database (for external connections)

## 🚀 Quick Start

### Prerequisites
- Docker installed on your system
- Docker Compose installed
- At least 2GB free RAM
- Ports 8000, 8080, and 3307 available

### 1. Clone and Setup
```bash
# Navigate to project directory
cd Golden-roze

# Build and start containers
docker-compose up --build
```

### 2. First Run Process
The system will automatically:
1. ✅ Build Laravel Docker image
2. ✅ Start MySQL container
3. ✅ Wait for MySQL to be ready
4. ✅ Create .env file with Docker configuration
5. ✅ Generate Laravel application key
6. ✅ Run database migrations
7. ✅ Seed database with sample data
8. ✅ Set proper file permissions
9. ✅ Start Nginx and PHP-FPM

### 3. Access Your Application
- **Application**: http://localhost:8000
- **phpMyAdmin**: http://localhost:8080
- **API Endpoints**: http://localhost:8000/api/

## 📊 Database Configuration

### Automatic Setup
On first run, the system automatically:
- Creates `goldenroze` database
- Runs all migrations
- Seeds with sample data (500 users, 40 travels, etc.)
- Creates admin account

### Database Credentials
- **Host**: mysql (internal) / localhost (external)
- **Port**: 3307
- **Database**: goldenroze
- **Username**: root
- **Password**: goldenroze123

### Admin Account
- **Email**: admin@goldenroze.com
- **Password**: admin123

## 🔧 Docker Commands

### Basic Operations
```bash
# Start containers
docker-compose up

# Start in background
docker-compose up -d

# Stop containers
docker-compose down

# Rebuild and start
docker-compose up --build

# View logs
docker-compose logs

# View specific service logs
docker-compose logs app
docker-compose logs mysql
```

### Development Commands
```bash
# Access Laravel container shell
docker-compose exec app bash

# Run Artisan commands
docker-compose exec app php artisan migrate
docker-compose exec app php artisan db:seed
docker-compose exec app php artisan cache:clear

# Access MySQL
docker-compose exec mysql mysql -u root -pgoldenroze123 goldenroze
```

### Database Operations
```bash
# Reset database (careful - deletes all data!)
docker-compose exec app php artisan migrate:fresh --seed

# Backup database
docker-compose exec mysql mysqldump -u root -pgoldenroze123 goldenroze > backup.sql

# Restore database
docker-compose exec -T mysql mysql -u root -pgoldenroze123 goldenroze < backup.sql
```

## 📁 Docker File Structure

```
Golden-roze/
├── Dockerfile                 # Laravel app container
├── docker-compose.yml         # Services configuration
├── .dockerignore              # Files to exclude from build
└── docker/
    ├── nginx.conf             # Nginx configuration
    ├── supervisord.conf       # Process manager config
    ├── php.ini                # PHP configuration
    ├── entrypoint.sh          # Startup script
    └── mysql/
        └── init.sql           # MySQL initialization
```

## 🔍 Container Details

### Laravel App Container
- **Base Image**: php:8.2-fpm
- **Web Server**: Nginx
- **Process Manager**: Supervisor
- **PHP Extensions**: pdo_mysql, mbstring, exif, pcntl, bcmath, gd, zip
- **Upload Limit**: 100MB
- **Memory Limit**: 512MB

### MySQL Container
- **Image**: mysql:8.0
- **Character Set**: utf8mb4
- **Collation**: utf8mb4_unicode_ci
- **Authentication**: mysql_native_password
- **Persistent Storage**: Docker volume

### phpMyAdmin Container
- **Image**: phpmyadmin/phpmyadmin
- **Auto-login**: Configured for root user
- **Features**: Full database management

## 🖼️ Image Upload Setup

### Upload Directories
The following directories are automatically created:
```
public/uploads/
├── categories/     # Category images (1.jpg to 20.jpg)
├── cities/         # City images (1.jpg to 20.jpg)
├── hotels/         # Hotel images (1.jpg to 40.jpg)
├── restaurants/    # Restaurant images (1.jpg to 40.jpg)
└── travel_images/  # Travel package images
```

### Adding Images
```bash
# Copy images to running container
docker cp /path/to/images/. goldenroze_app:/var/www/html/public/uploads/categories/

# Or mount local directory (add to docker-compose.yml volumes)
- ./images/categories:/var/www/html/public/uploads/categories
```

## 🧪 Testing Your Setup

### API Endpoints Test
```bash
# Test categories endpoint
curl http://localhost:8000/api/categories

# Test travels endpoint
curl http://localhost:8000/api/travels

# Test admin login
curl -X POST http://localhost:8000/api/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@goldenroze.com","password":"admin123"}'
```

### Database Test
```bash
# Check record counts
docker-compose exec app php artisan tinker
>>> App\Models\City::count()        // Should return 20
>>> App\Models\Travel::count()      // Should return 40
>>> App\Models\User::count()        // Should return 500
```

## 🔧 Environment Configuration

### Default Environment Variables
```env
DB_CONNECTION=mysql
DB_HOST=mysql
DB_PORT=3306
DB_DATABASE=goldenroze
DB_USERNAME=root
DB_PASSWORD=goldenroze123
APP_ENV=production
APP_DEBUG=false
```

### Custom Configuration
Create `.env` file to override defaults:
```bash
# Copy example
cp .env.example .env

# Edit as needed
nano .env

# Rebuild containers
docker-compose up --build
```

## 🔍 Troubleshooting

### Common Issues

#### Port Already in Use
```bash
# Check what's using the port
netstat -tulpn | grep :8000

# Change port in docker-compose.yml
ports:
  - "8001:80"  # Use port 8001 instead
```

#### Database Connection Failed
```bash
# Check MySQL container status
docker-compose ps

# View MySQL logs
docker-compose logs mysql

# Restart MySQL container
docker-compose restart mysql
```

#### Permission Issues
```bash
# Fix permissions
docker-compose exec app chown -R www-data:www-data /var/www/html/storage
docker-compose exec app chmod -R 755 /var/www/html/storage
```

#### Container Won't Start
```bash
# Check logs
docker-compose logs app

# Rebuild from scratch
docker-compose down
docker-compose up --build --force-recreate
```

### Performance Issues
```bash
# Increase memory limits in docker-compose.yml
environment:
  - PHP_MEMORY_LIMIT=1024M

# Or edit docker/php.ini
memory_limit = 1024M
```

## 🔄 Updates and Maintenance

### Updating Application
```bash
# Pull latest code
git pull

# Rebuild containers
docker-compose up --build

# Run new migrations
docker-compose exec app php artisan migrate
```

### Database Maintenance
```bash
# Optimize database
docker-compose exec app php artisan optimize

# Clear all caches
docker-compose exec app php artisan cache:clear
docker-compose exec app php artisan config:clear
docker-compose exec app php artisan route:clear
docker-compose exec app php artisan view:clear
```

### Container Cleanup
```bash
# Remove stopped containers
docker container prune

# Remove unused images
docker image prune

# Remove unused volumes (careful!)
docker volume prune
```

## 📊 Monitoring

### Container Status
```bash
# View running containers
docker-compose ps

# View resource usage
docker stats

# View container logs in real-time
docker-compose logs -f app
```

### Application Health
```bash
# Check Laravel status
curl http://localhost:8000/api/health

# Check database connection
docker-compose exec app php artisan tinker
>>> DB::connection()->getPdo()
```

## 🚀 Production Deployment

### Security Considerations
1. Change default passwords
2. Use environment-specific .env files
3. Enable HTTPS with SSL certificates
4. Configure firewall rules
5. Regular security updates

### Performance Optimization
1. Enable OPcache (already configured)
2. Use Redis for caching
3. Configure CDN for static assets
4. Database query optimization
5. Load balancing for multiple instances

## 📞 Support

### Getting Help
1. Check container logs: `docker-compose logs`
2. Verify all containers are running: `docker-compose ps`
3. Test database connectivity
4. Check file permissions
5. Review Laravel logs in `storage/logs/`

### Useful Resources
- [Docker Documentation](https://docs.docker.com/)
- [Laravel Documentation](https://laravel.com/docs)
- [MySQL Documentation](https://dev.mysql.com/doc/)

Your Golden Roze application is now fully containerized and ready for development or production deployment! 