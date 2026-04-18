import urllib.request
import urllib.parse
import json
import socket
import sys

# 设置输出编码
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

socket.setdefaulttimeout(10)

print("=" * 70)
print("Authentication Test")
print("=" * 70)

BASE_URL = "http://localhost:8000/api"

# Step 1: Login
print("\n[Step 1] Login with admin / admin123")
try:
    data = {'username': 'admin', 'password': 'admin123'}
    body = urllib.parse.urlencode(data).encode('utf-8')
    
    req = urllib.request.Request(
        f'{BASE_URL}/auth/login',
        data=body,
        headers={'Content-Type': 'application/x-www-form-urlencoded'}
    )
    
    with urllib.request.urlopen(req, timeout=10) as response:
        result = response.read().decode('utf-8')
        print(f"Status: {response.status}")
        print(f"Response: {result}")
        
        json_data = json.loads(result)
        token = json_data.get('access_token')
        if token:
            print("Login successful!")
            print(f"Token (first 80 chars): {token[:80]}...")
        else:
            print("ERROR: No token in response")
            token = None
            
except Exception as e:
    print(f"Login Error: {type(e).__name__}: {e}")
    token = None

if not token:
    print("\nCannot proceed without token. Exiting.")
    sys.exit(1)

# Step 2: Get current user info
print("\n[Step 2] Get current user info (with token)")
try:
    headers = {'Authorization': f'Bearer {token}'}
    print(f"Request URL: {BASE_URL}/auth/me")
    print(f"Authorization header: Bearer {token[:30]}...")
    
    req = urllib.request.Request(f'{BASE_URL}/auth/me', headers=headers)
    
    with urllib.request.urlopen(req, timeout=10) as response:
        result = response.read().decode('utf-8')
        print(f"Status: {response.status}")
        print(f"Response: {result}")
        
        user_info = json.loads(result)
        print("\nUser Info:")
        print(f"  ID: {user_info.get('id')}")
        print(f"  Username: {user_info.get('username')}")
        print(f"  Email: {user_info.get('email')}")
        print(f"  Is Admin: {user_info.get('is_admin')}")
        print(f"  Is Active: {user_info.get('is_active')}")
        
        if user_info.get('is_admin'):
            print("  Status: User IS an admin")
        else:
            print("  Status: User is NOT an admin!")
            print("\n  Please run this SQL:")
            print("  UPDATE users SET is_admin = 1 WHERE username = 'admin';")
            
except Exception as e:
    print(f"Error getting user info: {type(e).__name__}: {e}")

# Step 3: Test stats API
print("\n[Step 3] Test stats API (with token)")
try:
    headers = {'Authorization': f'Bearer {token}'}
    print(f"Request URL: {BASE_URL}/stats/")
    
    req = urllib.request.Request(f'{BASE_URL}/stats/', headers=headers)
    
    with urllib.request.urlopen(req, timeout=10) as response:
        result = response.read().decode('utf-8')
        print(f"Status: {response.status}")
        print(f"Response: {result}")
        
        stats = json.loads(result)
        print("\nStats Data:")
        print(f"  Users: {stats.get('user_count')}")
        print(f"  Pets: {stats.get('pet_count')}")
        print(f"  Products: {stats.get('product_count')}")
        print(f"  Orders: {stats.get('order_count')}")
        print("\nStats API: SUCCESS")
        
except urllib.error.HTTPError as e:
    print(f"HTTP Error: {e.code}")
    try:
        error_body = e.read().decode('utf-8')
        print(f"Error Details: {error_body}")
        
        print("\nAnalysis:")
        if e.code == 401:
            print("  401 = Not Authenticated")
            print("  Possible causes:")
            print("  - Token is invalid/expired")
            print("  - Authorization header not sent")
        elif e.code == 403:
            print("  403 = Forbidden (Permission denied)")
            print("  Possible causes:")
            print("  - User is not an admin (is_admin = False)")
            print("  - Run SQL: UPDATE users SET is_admin = 1 WHERE username = 'admin';")
            
    except:
        pass
except Exception as e:
    print(f"Error: {type(e).__name__}: {e}")

print("\n" + "=" * 70)
print("Summary")
print("=" * 70)
print("\nIf you see 'Not authenticated' in browser:")
print("  1. Open browser DevTools (F12)")
print("  2. Go to Network tab")
print("  3. Refresh the page")
print("  4. Click on the failed request (stats/)")
print("  5. Check 'Request Headers' section")
print("  6. Does it have 'Authorization: Bearer <token>'?")
print("\nIf NO Authorization header:")
print("  - Check if token is stored in localStorage")
print("  - Check axios interceptor is adding the header")
print("\nIf YES Authorization header but still 401:")
print("  - Token might be expired")
print("  - Try clearing localStorage and re-login")
