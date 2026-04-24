import requests
import json

BASE_URL = "http://localhost:8000/api"

def test_without_slash():
    print("=" * 60)
    print("测试: POST /api/products (没有斜杠)")
    print("=" * 60)
    
    # 1. 登录获取 token
    print("\n[步骤 1] 登录获取 token")
    login_url = f"{BASE_URL}/auth/login"
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    login_headers = {
        "Content-Type": "application/x-www-form-urlencoded"
    }
    
    try:
        response = requests.post(login_url, data=login_data, headers=login_headers)
        if response.status_code == 200:
            token = response.json().get("access_token")
            print(f"[OK] 登录成功，token: {token[:50]}...")
        else:
            print(f"[ERROR] 登录失败: {response.status_code}")
            return None
    except Exception as e:
        print(f"[ERROR] 登录异常: {e}")
        return None
    
    # 2. 测试 POST /api/products (没有斜杠)
    print("\n[步骤 2] 测试 POST /api/products (没有斜杠)")
    
    url = f"{BASE_URL}/products"  # 注意：没有斜杠
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    product_data = {
        "name": "测试商品-无斜杠",
        "image_url": "https://example.com/test.jpg",
        "description": "测试没有斜杠的 URL",
        "price": 99.99,
        "original_price": 129.99,
        "stock": 100,
        "category": "狗粮",
        "is_featured": 1,
        "is_active": 1
    }
    
    try:
        print(f"请求 URL: {url}")
        print(f"请求数据: {json.dumps(product_data, indent=2, ensure_ascii=False)}")
        
        response = requests.post(url, json=product_data, headers=headers, allow_redirects=False)
        
        print(f"\n状态码: {response.status_code}")
        print(f"响应头: {dict(response.headers)}")
        print(f"响应: {response.text[:1000]}")
        
        if response.status_code == 201:
            print("\n[OK] 产品创建成功 (没有斜杠的 URL)")
            return response.json()
        elif response.status_code == 307:
            print("\n[ERROR] 返回 307 重定向 - 需要重启后端服务")
            return None
        else:
            print(f"\n[ERROR] 产品创建失败")
            return None
            
    except Exception as e:
        print(f"\n[ERROR] 异常: {e}")
        import traceback
        traceback.print_exc()
        return None


def test_with_slash():
    print("\n" + "=" * 60)
    print("测试: POST /api/products/ (有斜杠)")
    print("=" * 60)
    
    # 1. 登录获取 token
    print("\n[步骤 1] 登录获取 token")
    login_url = f"{BASE_URL}/auth/login"
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    login_headers = {
        "Content-Type": "application/x-www-form-urlencoded"
    }
    
    try:
        response = requests.post(login_url, data=login_data, headers=login_headers)
        if response.status_code == 200:
            token = response.json().get("access_token")
            print(f"[OK] 登录成功，token: {token[:50]}...")
        else:
            print(f"[ERROR] 登录失败: {response.status_code}")
            return None
    except Exception as e:
        print(f"[ERROR] 登录异常: {e}")
        return None
    
    # 2. 测试 POST /api/products/ (有斜杠)
    print("\n[步骤 2] 测试 POST /api/products/ (有斜杠)")
    
    url = f"{BASE_URL}/products/"  # 注意：有斜杠
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    product_data = {
        "name": "测试商品-有斜杠",
        "image_url": "https://example.com/test2.jpg",
        "description": "测试有斜杠的 URL",
        "price": 59.99,
        "original_price": 79.99,
        "stock": 50,
        "category": "猫粮",
        "is_featured": 0,
        "is_active": 1
    }
    
    try:
        print(f"请求 URL: {url}")
        print(f"请求数据: {json.dumps(product_data, indent=2, ensure_ascii=False)}")
        
        response = requests.post(url, json=product_data, headers=headers)
        
        print(f"\n状态码: {response.status_code}")
        print(f"响应: {response.text[:1000]}")
        
        if response.status_code == 201:
            print("\n[OK] 产品创建成功 (有斜杠的 URL)")
            return response.json()
        else:
            print(f"\n[ERROR] 产品创建失败")
            return None
            
    except Exception as e:
        print(f"\n[ERROR] 异常: {e}")
        import traceback
        traceback.print_exc()
        return None


if __name__ == "__main__":
    test_without_slash()
    test_with_slash()
