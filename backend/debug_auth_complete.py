import urllib.request
import urllib.parse
import json
import socket

socket.setdefaulttimeout(10)

print("=" * 70)
print("Complete Authentication Debug Test")
print("=" * 70)
print()

BASE_URL = "http://localhost:8000/api"

# Step 1: Login to get token
print("Step 1: Login with admin / admin123")
print("-" * 50)
try:
    data = {
        'username': 'admin',
        'password': 'admin123'
    }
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
        if 'access_token' in json_data:
            token = json_data['access_token']
            print()
            print("✅ Login SUCCESS!")
            print(f"Token: {token[:100]}...")
            print(f"Token length: {len(token)}")
        else:
            print("❌ ERROR: No access_token in response")
            token = None
            
except urllib.error.HTTPError as e:
    print(f"❌ HTTP Error: {e.code}")
    token = None
    try:
        error_body = e.read().decode('utf-8')
        print(f"Error Details: {error_body}")
    except:
        pass
except Exception as e:
    print(f"❌ Error: {type(e).__name__}: {e}")
    token = None

print()

# Step 2: Test /api/auth/me with token
if token:
    print("Step 2: Test /api/auth/me with Authorization header")
    print("-" * 50)
    try:
        headers = {
            'Authorization': f'Bearer {token}'
        }
        print(f"Request URL: {BASE_URL}/auth/me")
        print(f"Headers: {headers}")
        
        req = urllib.request.Request(
            f'{BASE_URL}/auth/me',
            headers=headers
        )
        
        with urllib.request.urlopen(req, timeout=10) as response:
            result = response.read().decode('utf-8')
            print(f"Status: {response.status}")
            print(f"Response: {result}")
            
            user_info = json.loads(result)
            print()
            print("User Info:")
            print(f"  - ID: {user_info.get('id')}")
            print(f"  - Username: {user_info.get('username')}")
            print(f"  - Email: {user_info.get('email')}")
            print(f"  - Is Admin: {user_info.get('is_admin')}")
            print(f"  - Is Active: {user_info.get('is_active')}")
            
            if user_info.get('is_admin'):
                print("✅ User is ADMIN")
            else:
                print("⚠️ User is NOT an admin! Run SQL: UPDATE users SET is_admin = 1 WHERE username = 'admin';")
            
    except urllib.error.HTTPError as e:
        print(f"❌ HTTP Error: {e.code}")
        try:
            error_body = e.read().decode('utf-8')
            print(f"Error Details: {error_body}")
        except:
            pass
    except Exception as e:
        print(f"❌ Error: {type(e).__name__}: {e}")
else:
    print("Step 2: Skipped - no token")

print()

# Step 3: Test /api/stats/ with token
if token:
    print("Step 3: Test /api/stats/ with Authorization header")
    print("-" * 50)
    try:
        headers = {
            'Authorization': f'Bearer {token}'
        }
        print(f"Request URL: {BASE_URL}/stats/")
        print(f"Headers: {headers}")
        
        req = urllib.request.Request(
            f'{BASE_URL}/stats/',
            headers=headers
        )
        
        with urllib.request.urlopen(req, timeout=10) as response:
            result = response.read().decode('utf-8')
            print(f"Status: {response.status}")
            print(f"Response: {result}")
            
            stats = json.loads(result)
            print()
            print("✅ Stats Data:")
            print(f"  - User Count: {stats.get('user_count')}")
            print(f"  - Pet Count: {stats.get('pet_count')}")
            print(f"  - Product Count: {stats.get('product_count')}")
            print(f"  - Order Count: {stats.get('order_count')}")
            
    except urllib.error.HTTPError as e:
        print(f"❌ HTTP Error: {e.code}")
        try:
            error_body = e.read().decode('utf-8')
            print(f"Error Details: {error_body}")
            
            # Analyze error
            if e.code == 401:
                print()
                print("Analysis: 401 Unauthorized")
                print("Possible causes:")
                print("  1. Token is invalid or expired")
                print("  2. Authorization header format is incorrect")
                print("  3. Token was not sent with the request")
            elif e.code == 403:
                print()
                print("Analysis: 403 Forbidden")
                print("Possible causes:")
                print("  1. User is not an admin (is_admin = False)")
                print("  2. Run SQL: UPDATE users SET is_admin = 1 WHERE username = 'admin';")
        except:
            pass
    except Exception as e:
        print(f"❌ Error: {type(e).__name__}: {e}")
else:
    print("Step 3: Skipped - no token")

print()
print("=" * 70)
print("Debug Summary")
print("=" * 70)
print()

if token:
    print("Quick Checklist:")
    print("  [ ] 1. Is admin user's is_admin = True in database?")
    print("  [ ] 2. Is Authorization header correctly formatted as 'Bearer <token>'?")
    print("  [ ] 3. Is token being sent with every request?")
    print()
    print("If you see 'Not authenticated' (401):")
    print("  - The request is NOT carrying the Authorization header")
    print("  - Check browser Network tab to see if request has Authorization header")
    print()
    print("If you see '权限不足' (403):")
    print("  - User is authenticated but not an admin")
    print("  - Run: UPDATE users SET is_admin = 1 WHERE username = 'admin';")
