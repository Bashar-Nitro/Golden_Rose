<?php

/**
 * API Routes Test Script
 * This script tests all the API endpoints in the Golden Rose application
 */

$baseUrl = 'http://127.0.0.1:8000/api';
$authToken = null;
$userId = null;
$travelId = null;
$categoryId = null;
$cityId = null;
$restaurantId = null;
$hotelId = null;
$favoriteId = null;

// Helper function to make HTTP requests
function makeRequest($method, $url, $data = null, $token = null) {
    $ch = curl_init();
    
    curl_setopt($ch, CURLOPT_URL, $url);
    curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
    curl_setopt($ch, CURLOPT_CUSTOMREQUEST, $method);
    
    $headers = ['Content-Type: application/json'];
    if ($token) {
        $headers[] = 'Authorization: Bearer ' . $token;
    }
    curl_setopt($ch, CURLOPT_HTTPHEADER, $headers);
    
    if ($data && in_array($method, ['POST', 'PUT', 'PATCH'])) {
        curl_setopt($ch, CURLOPT_POSTFIELDS, json_encode($data));
    }
    
    $response = curl_exec($ch);
    $httpCode = curl_getinfo($ch, CURLINFO_HTTP_CODE);
    curl_close($ch);
    
    return [
        'status' => $httpCode,
        'body' => json_decode($response, true)
    ];
}

// Test function
function testEndpoint($name, $method, $endpoint, $data = null, $expectedStatus = 200) {
    global $baseUrl, $authToken;
    
    echo "\n🧪 Testing: $name\n";
    echo "   Method: $method\n";
    echo "   Endpoint: $endpoint\n";
    
    $response = makeRequest($method, $baseUrl . $endpoint, $data, $authToken);
    
    if ($response['status'] == $expectedStatus) {
        echo "   ✅ Status: {$response['status']} (Expected: $expectedStatus)\n";
        if (isset($response['body']['message'])) {
            echo "   📝 Message: {$response['body']['message']}\n";
        }
        return $response['body'];
    } else {
        echo "   ❌ Status: {$response['status']} (Expected: $expectedStatus)\n";
        if (isset($response['body']['message'])) {
            echo "   📝 Error: {$response['body']['message']}\n";
        }
        return null;
    }
}

echo "🚀 Starting API Routes Test\n";
echo "============================\n";

// 1. Test Registration
echo "\n📝 AUTHENTICATION TESTS\n";
echo "------------------------\n";

$registerData = [
    'fullname' => 'Test User',
    'email' => 'test@example.com',
    'password' => 'password123',
    'password_confirmation' => 'password123'
];

$registerResponse = testEndpoint('User Registration', 'POST', '/register', $registerData, 201);

// 2. Test Login
$loginData = [
    'email' => 'test@example.com',
    'password' => 'password123'
];

$loginResponse = testEndpoint('User Login', 'POST', '/login', $loginData);

if ($loginResponse && isset($loginResponse['token'])) {
    $authToken = $loginResponse['token'];
    echo "   🔑 Auth Token: " . substr($authToken, 0, 20) . "...\n";
}

// 3. Test Public Travel Routes (No Auth Required)
echo "\n🌍 PUBLIC TRAVEL ROUTES\n";
echo "------------------------\n";

testEndpoint('Get All Travels', 'GET', '/travels');
testEndpoint('Search Travels', 'GET', '/travels/search?query=test');

// 4. Test Admin Routes (Need Admin Auth)
echo "\n👑 ADMIN ROUTES TESTS\n";
echo "---------------------\n";

// Create Category
$categoryData = ['name' => 'Adventure'];
$categoryResponse = testEndpoint('Create Category', 'POST', '/categories', $categoryData, 201);
if ($categoryResponse && isset($categoryResponse['id'])) {
    $categoryId = $categoryResponse['id'];
}

testEndpoint('Get Categories', 'GET', '/categories');

// Create City
$cityData = ['name' => 'Test City'];
$cityResponse = testEndpoint('Create City', 'POST', '/city', $cityData, 201);
if ($cityResponse && isset($cityResponse['id'])) {
    $cityId = $cityResponse['id'];
}

testEndpoint('Get Cities', 'GET', '/city');

// Create Restaurant
if ($cityId) {
    $restaurantData = [
        'name' => 'Test Restaurant',
        'city_id' => $cityId
    ];
    $restaurantResponse = testEndpoint('Create Restaurant', 'POST', '/restaurant', $restaurantData, 201);
    if ($restaurantResponse && isset($restaurantResponse['id'])) {
        $restaurantId = $restaurantResponse['id'];
    }
}

testEndpoint('Get Restaurants', 'GET', '/restaurant');

// Create Hotel
if ($cityId) {
    $hotelData = [
        'name' => 'Test Hotel',
        'city_id' => $cityId
    ];
    $hotelResponse = testEndpoint('Create Hotel', 'POST', '/hotel', $hotelData, 201);
    if ($hotelResponse && isset($hotelResponse['id'])) {
        $hotelId = $hotelResponse['id'];
    }
}

testEndpoint('Get Hotels', 'GET', '/hotel');

// Create Travel
if ($categoryId && $restaurantId && $hotelId) {
    $travelData = [
        'name' => 'Test Travel Package',
        'restaurant_id' => $restaurantId,
        'hotel_id' => $hotelId,
        'cost' => 299.99,
        'is_group' => true,
        'start_date' => '2024-12-01',
        'end_date' => '2024-12-07',
        'category_id' => $categoryId
    ];
    $travelResponse = testEndpoint('Create Travel', 'POST', '/travel', $travelData, 201);
    if ($travelResponse && isset($travelResponse['id'])) {
        $travelId = $travelResponse['id'];
    }
}

testEndpoint('Get Admin Travels', 'GET', '/travel');

// 5. Test User Profile Routes
echo "\n👤 PROFILE ROUTES TESTS\n";
echo "-----------------------\n";

testEndpoint('Get Profile', 'GET', '/profile');

$profileData = [
    'fullname' => 'Updated Test User',
    'phone' => '+1234567890',
    'address' => '123 Test Street',
    'date_of_birth' => '1990-01-01',
    'gender' => 'male'
];

testEndpoint('Update Profile', 'PUT', '/profile', $profileData);
testEndpoint('Get Updated Profile', 'GET', '/profile');

// 6. Test Travel User Routes
echo "\n🎫 USER TRAVEL ROUTES\n";
echo "---------------------\n";

if ($travelId) {
    testEndpoint('Get Travel Details', 'GET', "/travels/$travelId");
    testEndpoint('Get Travel by Category', 'GET', "/travels/category/$categoryId");
    testEndpoint('Get Travel Reviews', 'GET', "/travels/$travelId/reviews");
    testEndpoint('Get Travel Review Average', 'GET', "/travels/$travelId/review");
    
    // Register for travel
    $registerTravelData = ['is_paid' => true];
    testEndpoint('Register for Travel', 'POST', "/travels/$travelId/register", $registerTravelData);
    
    testEndpoint('Get Registered Travels', 'GET', '/registered-travels');
    
    // Add Review
    $reviewData = [
        'comment' => 'Great travel experience!',
        'rate' => 5
    ];
    testEndpoint('Add Travel Review', 'POST', "/travels/$travelId/reviews", $reviewData, 201);
    
    testEndpoint('Get Travel Reviews After Adding', 'GET', "/travels/$travelId/reviews");
}

// 7. Test Favorites Routes
echo "\n❤️ FAVORITES ROUTES TESTS\n";
echo "-------------------------\n";

testEndpoint('Get Favorites (Empty)', 'GET', '/favorites');

if ($travelId) {
    $favoriteData = ['travel_id' => $travelId];
    $favoriteResponse = testEndpoint('Add to Favorites', 'POST', '/favorites', $favoriteData, 201);
    if ($favoriteResponse && isset($favoriteResponse['data']['id'])) {
        $favoriteId = $favoriteResponse['data']['id'];
    }
    
    testEndpoint('Get Favorites (With Items)', 'GET', '/favorites');
    
    if ($favoriteId) {
        testEndpoint('Remove from Favorites', 'DELETE', "/favorites/$favoriteId");
        testEndpoint('Get Favorites (After Removal)', 'GET', '/favorites');
    }
}

// 8. Test Admin Management Routes
echo "\n🔧 ADMIN MANAGEMENT TESTS\n";
echo "-------------------------\n";

testEndpoint('Get Registered Users for Travels', 'GET', '/registered-users-travels');

// Update tests
if ($categoryId) {
    $updateCategoryData = ['name' => 'Updated Adventure'];
    testEndpoint('Update Category', 'PUT', "/categories/$categoryId", $updateCategoryData);
}

if ($cityId) {
    $updateCityData = ['name' => 'Updated Test City'];
    testEndpoint('Update City', 'PATCH', "/city/$cityId", $updateCityData);
}

if ($restaurantId) {
    $updateRestaurantData = ['name' => 'Updated Test Restaurant'];
    testEndpoint('Update Restaurant', 'PATCH', "/restaurant/$restaurantId", $updateRestaurantData);
}

if ($hotelId) {
    $updateHotelData = ['name' => 'Updated Test Hotel'];
    testEndpoint('Update Hotel', 'PATCH', "/hotel/$hotelId", $updateHotelData);
}

// 9. Test Delete Operations
echo "\n🗑️ DELETE OPERATIONS TESTS\n";
echo "---------------------------\n";

if ($travelId) {
    testEndpoint('Delete Travel', 'DELETE', "/travel/$travelId");
}

if ($hotelId) {
    testEndpoint('Delete Hotel', 'DELETE', "/hotel/$hotelId");
}

if ($restaurantId) {
    testEndpoint('Delete Restaurant', 'DELETE', "/restaurant/$restaurantId");
}

if ($cityId) {
    testEndpoint('Delete City', 'DELETE', "/city/$cityId");
}

if ($categoryId) {
    testEndpoint('Delete Category', 'DELETE', "/categories/$categoryId");
}

echo "\n✅ API Routes Testing Complete!\n";
echo "================================\n";
echo "📊 Summary: All major API endpoints have been tested\n";
echo "🔍 Check the output above for any failed tests\n";
echo "💡 Note: Some tests may fail if you're not logged in as an admin user\n";

?> 