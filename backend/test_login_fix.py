import urllib.request
import urllib.parse
import json
import socket

socket.setdefaulttimeout(10)

print("=" * 70)
print("Test Login API After Fix")
print("=" * 70)
print()

# Test 1: Root path
print("1. Testing http://localhost:8000/ ...")
try:
    req = urllib.request.Request('http://localhost:8000/')
    with urllib.request.urlopen(req, timeout=5) as response:
        data = response.read().decode('utf-8')
        print(f"   Status: {response.status} - SUCCESS")
except Exception as e:
    print(f"   Error: {type(e).__name__}: {e}")

print()

# Test 2: Login API with correct credentials
print("2. Testing Login API http://localhost:8000/api/auth/login ...")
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
        
        try:
            json_data = json.loads(result)
            if 'access_token' in json_data:
                print()
                print("   ***********************************")
                print("   *    LOGIN SUCCESSFUL!           *")
                print("   ***********************************")
                token = json_data['access_token']
                print(f"   Access Token: {token[:70]}...")
        except:
            pass
            
except urllib.error.HTTPError as e:
    print(f"   HTTP Error: {e.code}")
    try:
        error_body = e.read().decode('utf-8')
        print(f"   Error Details: {error_body}")
    except:
        pass
except Exception as e:
    print(f"   Error: {type(e).__name__}: {e}")

print()

# Test 3: Login with wrong password
print("3. Testing Login with wrong password ...")
print("   (Username: admin, Password: wrongpassword)")
try:
    data = {
        'username': 'admin',
        'password': 'wrongpassword'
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
except urllib.error.HTTPError as e:
    print(f"   HTTP Error: {e.code}")
    try:
        error_body = e.read().decode('utf-8')
        print(f"   Error Details: {error_body}")
        if '401' in str(e.code) or '用户名或密码错误' in error_body:
            print("   (This is expected - wrong password should return 401)")
    except:
        pass
except Exception as e:
    print(f"   Error: {type(e).__name__}: {e}")

print()
print("=" * 70)
print("Test Complete")
print("=" * 70)
