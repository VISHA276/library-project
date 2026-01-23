import requests
import json

# Test the signup API
url = 'http://localhost:8000/api/auth/register/'

# Test data
test_data = {
    'username': 'testuser001',
    'email': 'testuser001@example.com',
    'password': 'testpass123',
    'password2': 'testpass123',
    'first_name': 'Test',
    'last_name': 'User',
    'phone': '1234567890',
    'address': 'Test Address'
}

print(f"Testing signup API at {url}")
print(f"Test data: {json.dumps(test_data, indent=2)}")

try:
    response = requests.post(url, json=test_data)
    print(f"\nStatus Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    if response.status_code == 201:
        print("\n✓ Signup successful!")
    else:
        print("\n✗ Signup failed!")
        
except Exception as e:
    print(f"Error: {e}")
