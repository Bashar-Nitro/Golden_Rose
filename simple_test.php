<?php

$baseUrl = 'http://127.0.0.1:8000/api';

function makeRequest($method, $url, $data = null, $token = null) {
    $ch = curl_init();
    
    curl_setopt($ch, CURLOPT_URL, $url);
    curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
    curl_setopt($ch, CURLOPT_CUSTOMREQUEST, $method);
    curl_setopt($ch, CURLOPT_VERBOSE, true);
    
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
    $error = curl_error($ch);
    curl_close($ch);
    
    echo "URL: $url\n";
    echo "Method: $method\n";
    echo "Status: $httpCode\n";
    if ($error) {
        echo "cURL Error: $error\n";
    }
    echo "Response: $response\n";
    echo "---\n";
    
    return [
        'status' => $httpCode,
        'body' => json_decode($response, true),
        'raw' => $response
    ];
}

echo "Testing API endpoints step by step...\n\n";

// Test 1: Public endpoint
echo "1. Testing public travels endpoint:\n";
makeRequest('GET', $baseUrl . '/travels');

// Test 2: Registration
echo "\n2. Testing user registration:\n";
$registerData = [
    'fullname' => 'Test User',
    'email' => 'test' . time() . '@example.com', // Unique email
    'password' => 'password123',
    'password_confirmation' => 'password123'
];
$registerResponse = makeRequest('POST', $baseUrl . '/register', $registerData);

// Test 3: Login
echo "\n3. Testing user login:\n";
if ($registerResponse['status'] == 201) {
    $loginData = [
        'email' => $registerData['email'],
        'password' => 'password123'
    ];
    $loginResponse = makeRequest('POST', $baseUrl . '/login', $loginData);
    
    if ($loginResponse['status'] == 200 && isset($loginResponse['body']['token'])) {
        $token = $loginResponse['body']['token'];
        echo "Got token: " . substr($token, 0, 20) . "...\n";
        
        // Test 4: Profile endpoint with auth
        echo "\n4. Testing profile endpoint with auth:\n";
        makeRequest('GET', $baseUrl . '/profile', null, $token);
        
        // Test 5: Favorites endpoint with auth
        echo "\n5. Testing favorites endpoint with auth:\n";
        makeRequest('GET', $baseUrl . '/favorites', null, $token);
    }
} else {
    echo "Registration failed, skipping login test\n";
}

echo "\nDone!\n";

?> 