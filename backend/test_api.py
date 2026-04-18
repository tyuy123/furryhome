import urllib.request
import urllib.parse
import json
import socket
import sys

# 设置默认超时
socket.setdefaulttimeout(10)

print("=" * 60)
print("Test Backend API Connection")
print("=" * 60)
print()

# Test 1: Root path
print("1. Testing http://localhost:8000/ ...")
try:
    req = urllib.request.Request('http://localhost:8000/')
    with urllib.request.urlopen(req, timeout=5) as response:
        data = response.read().decode('utf-8')
        print(f"   Status: {response.status}")
        print(f"   Response: {data[:200]}...")
except Exception as e:
    print(f"   Error: {type(e).__name__}: {e}")

print()

# Test 2: Health check
print("2. Testing http://localhost:8000/health ...")
try:
    req = urllib.request.Request('http://localhost:8000/health')
    with urllib.request.urlopen(req, timeout=5) as response:
        data = response.read().decode('utf-8')
        print(f"   Status: {response.status}")
        print(f"   Response: {data}")
except Exception as e:
    print(f"   Error: {type(e).__name__}: {e}")

print()

# Test 3: Login API
print("3. Testing Login API http://localhost:8000/api/auth/login ...")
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
                print("   Login SUCCESS!")
                token = json_data['access_token']
                print(f"   Token: {token[:50]}...")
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
print("=" * 60)
print("Test Complete")
print("=" * 60)
