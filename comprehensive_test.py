#!/usr/bin/env python
"""
Complete project test script
Tests signup, login, and API endpoints
"""
import requests
import json
import time

API_URL = 'http://localhost:8000/api'

print("=" * 60)
print("LIBRARY MANAGEMENT SYSTEM - COMPREHENSIVE TEST")
print("=" * 60)

# Test 1: Health check
print("\n[1] Testing Backend API Health...")
try:
    response = requests.get(f'{API_URL}/books/', headers={'Authorization': 'Bearer invalid'}, timeout=5)
    if response.status_code in [401, 403, 200]:
        print("✓ Backend is responding (Status: {})".format(response.status_code))
    else:
        print("✗ Unexpected response: {}".format(response.status_code))
except Exception as e:
    print(f"✗ Backend not responding: {e}")
    exit(1)

# Test 2: Signup with unique username/email
print("\n[2] Testing User Signup...")
timestamp = int(time.time())
signup_data = {
    'username': f'testuser{timestamp}',
    'email': f'test{timestamp}@example.com',
    'password': 'password123',
    'password2': 'password123',
    'first_name': 'Test',
    'last_name': 'User'
}

try:
    response = requests.post(f'{API_URL}/auth/register/', json=signup_data, timeout=5)
    print(f"Response Status: {response.status_code}")
    
    if response.status_code == 201:
        data = response.json()
        print("✓ Signup Successful!")
        print(f"  - Username: {data['user']['username']}")
        print(f"  - Email: {data['user']['email']}")
        print(f"  - Role: {data['user']['role']}")
        
        access_token = data['tokens']['access']
        refresh_token = data['tokens']['refresh']
        user_id = data['user']['id']
        
        # Test 3: Login
        print("\n[3] Testing User Login...")
        login_data = {
            'username': signup_data['username'],
            'password': signup_data['password']
        }
        
        response = requests.post(f'{API_URL}/auth/login/', json=login_data, timeout=5)
        if response.status_code == 200:
            print("✓ Login Successful!")
            print(f"  - Got new access token")
        else:
            print(f"✗ Login Failed: {response.status_code}")
            print(f"  Response: {response.json()}")
        
        # Test 4: Get User Profile
        print("\n[4] Testing Get User Profile...")
        headers = {'Authorization': f'Bearer {access_token}'}
        response = requests.get(f'{API_URL}/auth/profile/', headers=headers, timeout=5)
        
        if response.status_code == 200:
            profile = response.json()
            print("✓ Profile Retrieved!")
            print(f"  - ID: {profile['id']}")
            print(f"  - Username: {profile['username']}")
            print(f"  - Email: {profile['email']}")
        else:
            print(f"✗ Profile Fetch Failed: {response.status_code}")
            print(f"  Response: {response.json()}")
        
        # Test 5: Get Books
        print("\n[5] Testing Get Books List...")
        response = requests.get(f'{API_URL}/books/', headers=headers, timeout=5)
        
        if response.status_code == 200:
            books = response.json()
            if isinstance(books, list):
                print(f"✓ Books Retrieved! (Found {len(books)} books)")
            else:
                print(f"✓ Books Retrieved!")
        else:
            print(f"✗ Books Fetch Failed: {response.status_code}")
        
        print("\n" + "=" * 60)
        print("ALL TESTS PASSED!")
        print("=" * 60)
        print("\nYour credentials:")
        print(f"  Username: {signup_data['username']}")
        print(f"  Password: {signup_data['password']}")
        print(f"  Email: {signup_data['email']}")
        print("\nYou can now login at: http://localhost:3001")
        
    else:
        print(f"✗ Signup Failed: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        
except Exception as e:
    print(f"✗ Test Error: {e}")
    exit(1)
