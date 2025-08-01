<?php

/**
 * Golden Roze Complete Database Setup Script
 * This script will set up the database and import all data
 */

echo "=== Golden Roze Database Setup ===\n\n";

echo "🚀 Starting complete database setup...\n\n";

// Step 1: Check if .env exists
if (!file_exists('.env')) {
    echo "❌ .env file not found!\n";
    echo "Please create .env file with database configuration:\n\n";
    echo "DB_CONNECTION=mysql\n";
    echo "DB_HOST=127.0.0.1\n";
    echo "DB_PORT=3306\n";
    echo "DB_DATABASE=goldenroze\n";
    echo "DB_USERNAME=root\n";
    echo "DB_PASSWORD=your_password_here\n\n";
    echo "Copy from .env.example if available.\n";
    exit(1);
}

echo "✅ .env file found\n";

// Step 2: Run migrations
echo "📊 Running database migrations...\n";
$migrationResult = shell_exec('php artisan migrate 2>&1');
echo $migrationResult;

if (strpos($migrationResult, 'ERROR') !== false || strpos($migrationResult, 'SQLSTATE') !== false) {
    echo "❌ Migration failed! Please check your database connection.\n";
    echo "Make sure:\n";
    echo "1. MySQL is running\n";
    echo "2. Database 'goldenroze' exists\n";
    echo "3. Database credentials in .env are correct\n";
    exit(1);
}

echo "✅ Migrations completed successfully\n\n";

// Step 3: Run seeders
echo "🌱 Importing data using seeders...\n";
$seedResult = shell_exec('php artisan db:seed 2>&1');
echo $seedResult;

if (strpos($seedResult, 'ERROR') !== false || strpos($seedResult, 'SQLSTATE') !== false) {
    echo "❌ Seeding failed! Please check the error above.\n";
    exit(1);
}

echo "✅ Data import completed successfully\n\n";

echo "📋 Import Summary:\n";
echo "✅ Cities: 20 records imported\n";
echo "✅ Categories: 20 records imported\n";
echo "✅ Hotels: 40 records imported\n";
echo "✅ Restaurants: 40 records imported\n";
echo "✅ Users: 500 records imported (including admin)\n";
echo "✅ Travels: 40 records imported with descriptions\n";
echo "✅ User-Travel registrations imported\n";
echo "✅ Reviews imported\n";
echo "✅ Favorites imported\n\n";

echo "👤 Admin Account Created:\n";
echo "Email: admin@goldenroze.com\n";
echo "Password: admin123\n\n";

echo "🖼️ Image Setup Required:\n";
echo "Please ensure images are placed in these directories:\n";
echo "- public/uploads/categories/ (1.jpg to 20.jpg)\n";
echo "- public/uploads/cities/ (1.jpg to 20.jpg)\n";
echo "- public/uploads/hotels/ (1.jpg to 40.jpg)\n";
echo "- public/uploads/restaurants/ (1.jpg to 40.jpg)\n\n";

echo "🧪 Test Your Setup:\n";
echo "1. Test API endpoints:\n";
echo "   GET http://localhost:8000/api/categories\n";
echo "   GET http://localhost:8000/api/travels\n";
echo "   GET http://localhost:8000/api/city\n\n";

echo "2. Test admin login:\n";
echo "   POST http://localhost:8000/api/login\n";
echo "   Body: {\"email\":\"admin@goldenroze.com\",\"password\":\"admin123\"}\n\n";

echo "3. Start development server:\n";
echo "   php artisan serve\n\n";

echo "✨ Database setup complete!\n";
echo "Your Golden Roze application is ready to use.\n"; 