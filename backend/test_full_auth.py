import urllib.request
import urllib.parse
import json
import socket

socket.setdefaulttimeout(10)

print("=" * 70)
print("Full Authentication Flow Test")
print("=" * 70)
print()

# Step 1: Login to get token
print("Step 1: Login to get access token...")
print("   (Username: admin, Password: admin123)")
try:
    data = {
        'username': 'admin',
        'password': 'admin123'
    }
    body = urllib.parse.urlencode(data).encode('utf-8')
    
    req = urllib.request.Request(
        'http://localhost:8000/api/auth/login',
        data=body,
        headers={'Content-Type': 'application/x-www-form-urlencoded'}
    )
    
    with urllib.request.urlopen(req, timeout=10) as response:
        result = response.read().decode('utf-8')
        print(f"   Status: {response.status}")
        print(f"   Response: {result}")
        
        json_data = json.loads(result)
        if 'access_token' in json_data:
            token = json_data['access_token']
            print()
            print("   ***********************************")
            print("   *    LOGIN SUCCESS!              *")
            print("   ***********************************")
            print(f"   Token: {token[:80]}...")
            print(f"   Token length: {len(token)}")
        else:
            print("   ERROR: No access_token in response")
            token = None
            
except urllib.error.HTTPError as e:
    print(f"   HTTP Error: {e.code}")
    token = None
    try:
        error_body = e.read().decode('utf-8')
        print(f"   Error Details: {error_body}")
    except:
        pass
except Exception as e:
    print(f"   Error: {type(e).__name__}: {e}")
    token = None

print()

# Step 2: Test /api/auth/me with token
if token:
    print("Step 2: Test /api/auth/me with token...")
    try:
        req = urllib.request.Request(
            'http://localhost:8000/api/auth/me',
            headers={
                'Authorization': f'Bearer {token}'
            }
        )
        
        with urllib.request.urlopen(req, timeout=10) as response:
            result = response.read().decode('utf-8')
            print(f"   Status: {response.status}")
            print(f"   Response: {result}")
            
            user_info = json.loads(result)
            print()
            print("   User Info:")
            print(f"   - ID: {user_info.get('id')}")
            print(f"   - Username: {user_info.get('username')}")
            print(f"   - Is Admin: {user_info.get('is_admin')}")
            print(f"   - Is Active: {user_info.get('is_active')}")
            
    except urllib.error.HTTPError as e:
        print(f"   HTTP Error: {e.code}")
        try:
            error_body = e.read().decode('utf-8')
            print(f"   Error Details: {error_body}")
        except:
            pass
    except Exception as e:
        print(f"   Error: {type(e).__name__}: {e}")
else:
    print("Step 2: Skipped - no token available")

print()

# Step 3: Test /api/stats/ with token
if token:
    print("Step 3: Test /api/stats/ with token...")
    try:
        req = urllib.request.Request(
            'http://localhost:8000/api/stats/',
            headers={
                'Authorization': f'Bearer {token}'
            }
        )
        
        with urllib.request.urlopen(req, timeout=10) as response:
            result = response.read().decode('utf-8')
            print(f"   Status: {response.status}")
            print(f"   Response: {result}")
            
            stats = json.loads(result)
            print()
            print("   Stats Data:")
            print(f"   - User Count: {stats.get('user_count')}")
            print(f"   - Pet Count: {stats.get('pet_count')}")
            print(f"   - Product Count: {stats.get('product_count')}")
            print(f"   - Order Count: {stats.get('order_count')}")
            
    except urllib.error.HTTPError as e:
        print(f"   HTTP Error: {e.code}")
        try:
            error_body = e.read().decode('utf-8')
            print(f"   Error Details: {error_body}")
        except:
            pass
    except Exception as e:
        print(f"   Error: {type(e).__name__}: {e}")
else:
    print("Step 3: Skipped - no token available")

print()
print("=" * 70)
print("Test Complete")
print("=" * 70)
