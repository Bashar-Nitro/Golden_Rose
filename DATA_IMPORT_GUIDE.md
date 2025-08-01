# Golden Roze Data Import Guide

## Overview
This guide explains how to import all CSV data into the Golden Roze Laravel application database with proper image paths and relationships.

## 📋 Data Summary

### Imported Data
- **Cities**: 20 Syrian cities with image paths
- **Categories**: 20 travel categories with image paths  
- **Hotels**: 40 hotels across all cities with image paths
- **Restaurants**: 40 restaurants across all cities with image paths
- **Users**: 500 users (1 admin + 499 regular users)
- **Travels**: 40 travel packages with detailed descriptions
- **User-Travel Registrations**: Sample user registrations
- **Reviews**: Sample reviews with ratings (1-10 scale)
- **Favorites**: Sample favorite travels

### Image Directory Structure
```
public/uploads/
├── categories/     (1.jpg to 20.jpg)
├── cities/         (1.jpg to 20.jpg)  
├── hotels/         (1.jpg to 40.jpg)
├── restaurants/    (1.jpg to 40.jpg)
└── travel_images/  (existing travel images)
```

## 🚀 Quick Setup

### Option 1: Automated Setup
```bash
php setup_database.php
```

### Option 2: Manual Setup
```bash
# 1. Configure database in .env
# 2. Run migrations
php artisan migrate

# 3. Import data
php artisan db:seed
```

## 📊 Data Details

### Cities (20 records)
- Damascus, Aleppo, Homs, Hama, Latakia
- Tartus, Raqqa, DeirEzzor, Hasakah, Qamishli
- Suweida, Daraa, Idlib, Palmyra, Baniyas
- Salamiyeh, Maaloula, Zabadani, Manbij, Azaz

**Image Format**: `uploads/cities/{id}.jpg`

### Categories (20 records)
- Adventure, History, Religion, Nature, Beach
- Culture, Food, Photography, Family, Winter
- Hiking, Camping, Relaxation, Shopping, Festival
- Wildlife, Wellness, Urban, Educational, Romantic

**Image Format**: `uploads/categories/{id}.jpg`

### Hotels (40 records)
- 2 hotels per city
- Linked to cities via foreign key
- Examples: Four Seasons Hotel, Cham Palace Hotel, Sheraton Hotel

**Image Format**: `uploads/hotels/{id}.jpg`

### Restaurants (40 records)
- 2 restaurants per city
- Linked to cities via foreign key
- Examples: Damascus Traditional Restaurant, Aleppo Citadel Restaurant

**Image Format**: `uploads/restaurants/{id}.jpg`

### Featured Travel Packages
1. **Damascus Heritage Tour** - $850 (History)
   - 5-day tour of Damascus historical sites
   - Includes Umayyad Mosque, Old City, traditional workshops

2. **Aleppo Cultural Journey** - $650 (Culture)
   - 4-day UNESCO World Heritage site tour
   - Historic citadel, traditional souks, authentic hammams

3. **Latakia Beach Retreat** - $450 (Beach)
   - Mediterranean coast relaxation
   - Pristine beaches, fresh seafood, sunset views

4. **Palmyra Archaeological Adventure** - $750 (History)
   - Ancient ruins exploration
   - Temple of Bel, Roman Theatre, Valley of Tombs

5. **Maaloula Christian Heritage** - $320 (Religion)
   - Ancient Christian village
   - Aramaic language experience, monasteries

## 👤 User Accounts

### Admin Account
- **Email**: admin@goldenroze.com
- **Password**: admin123
- **Role**: Administrator (full access)

### Sample User Accounts
- **Email**: ahmad@example.com
- **Email**: fatima@example.com  
- **Email**: omar@example.com
- **Password**: password123 (for all users)

## 🔗 Data Relationships

### Foreign Key Relationships
- Hotels → Cities (hotel.city_id → cities.id)
- Restaurants → Cities (restaurant.city_id → cities.id)
- Travels → Hotels (travel.hotel_id → hotels.id)
- Travels → Restaurants (travel.restaurant_id → restaurants.id)
- Travels → Categories (travel.category_id → categories.id)

### Pivot Tables
- User-Travel (user_travels): Users registered for travels
- Reviews: User reviews for travels (unique constraint)
- Favorites: User favorite travels

## 🖼️ Image Setup

### Image Naming Convention
All images follow the pattern: `{id}.jpg`

### Required Images
- **Categories**: 1.jpg to 20.jpg
- **Cities**: 1.jpg to 20.jpg
- **Hotels**: 1.jpg to 40.jpg
- **Restaurants**: 1.jpg to 40.jpg

### Image Placement
Place images in their respective directories under `public/uploads/`

## 📡 API Endpoints

### Test Endpoints
```bash
# Get all categories with images
GET /api/categories

# Get all cities with images  
GET /api/city

# Get all hotels with images
GET /api/hotel

# Get all restaurants with images
GET /api/restaurant

# Get all travels with descriptions
GET /api/travels

# Admin login
POST /api/login
Body: {"email":"admin@goldenroze.com","password":"admin123"}
```

### Sample API Response
```json
{
  "id": 1,
  "name": "Damascus",
  "image": "uploads/cities/1.jpg",
  "created_at": "2024-06-13T18:00:00.000000Z",
  "updated_at": "2024-06-13T18:00:00.000000Z"
}
```

## 🔧 Database Configuration

### .env Requirements
```env
DB_CONNECTION=mysql
DB_HOST=127.0.0.1
DB_PORT=3306
DB_DATABASE=goldenroze
DB_USERNAME=root
DB_PASSWORD=your_password_here
```

### Prerequisites
- MySQL server running
- Database `goldenroze` created
- PHP 8.1+ with required extensions
- Composer dependencies installed

## 🧪 Testing

### Verify Data Import
```bash
# Check record counts
php artisan tinker
>>> App\Models\City::count()        // Should return 20
>>> App\Models\Category::count()    // Should return 20
>>> App\Models\Hotel::count()       // Should return 40
>>> App\Models\Restaurant::count()  // Should return 40
>>> App\Models\User::count()        // Should return 500
>>> App\Models\Travel::count()      // Should return 40
```

### Test API Endpoints
```bash
# Start development server
php artisan serve

# Test endpoints
curl http://localhost:8000/api/categories
curl http://localhost:8000/api/travels
```

## 🔍 Troubleshooting

### Common Issues

#### Migration Errors
- **Issue**: Database connection failed
- **Solution**: Check .env database credentials
- **Solution**: Ensure MySQL is running
- **Solution**: Verify database exists

#### Seeding Errors
- **Issue**: Foreign key constraint errors
- **Solution**: Ensure migrations ran successfully
- **Solution**: Check seeder order in DatabaseSeeder

#### Image Issues
- **Issue**: Images not displaying
- **Solution**: Verify images exist in correct directories
- **Solution**: Check file permissions
- **Solution**: Ensure correct naming convention

### Error Messages

#### "SQLSTATE[HY000] [1045] Access denied"
- Check database username/password in .env
- Verify MySQL user has proper permissions

#### "Base table or view not found"
- Run migrations first: `php artisan migrate`
- Check if all migration files exist

#### "Integrity constraint violation"
- Ensure foreign key references exist
- Check seeder data for invalid IDs

## 📁 File Structure

### Seeders Created
```
database/seeders/
├── DatabaseSeeder.php      (Main seeder)
├── CitySeeder.php         (Cities data)
├── CategorySeeder.php     (Categories data)
├── HotelSeeder.php        (Hotels data)
├── RestaurantSeeder.php   (Restaurants data)
├── UserSeeder.php         (Users data)
├── TravelSeeder.php       (Travels data)
├── UserTravelSeeder.php   (User registrations)
├── ReviewSeeder.php       (Reviews data)
└── FavoriteSeeder.php     (Favorites data)
```

### Helper Scripts
- `import_data.php` - Data import overview
- `setup_database.php` - Automated setup script
- `DATA_IMPORT_GUIDE.md` - This documentation

## 🎯 Next Steps

1. **Run the import**: `php setup_database.php`
2. **Place images** in upload directories
3. **Test API endpoints** to verify data
4. **Start development**: `php artisan serve`
5. **Begin frontend integration**

## 📞 Support

If you encounter issues:
1. Check Laravel logs: `storage/logs/laravel.log`
2. Verify database connection
3. Ensure all prerequisites are met
4. Check file permissions

## ✨ Features Included

- **Image Upload Support**: All entities support image uploads
- **Travel Descriptions**: Rich text descriptions for travels
- **Review System**: User reviews with ratings (1-10)
- **Favorites System**: Users can favorite travels
- **Admin Panel**: Full CRUD operations for admins
- **User Authentication**: JWT-based authentication
- **AI Integration**: Ready for AI recommendation system

Your Golden Roze application is now ready with comprehensive sample data! 