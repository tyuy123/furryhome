import requests
import json

BASE_URL = "http://localhost:8000/api"

def test_full_auth_flow():
    print("=" * 60)
    print("完整认证流程测试")
    print("=" * 60)
    
    # 1. 登录获取 token
    print("\n[步骤 1] 登录获取 token")
    print("-" * 40)
    
    url = f"{BASE_URL}/auth/login"
    data = {
        "username": "admin",
        "password": "admin123"
    }
    headers = {
        "Content-Type": "application/x-www-form-urlencoded"
    }
    
    try:
        response = requests.post(url, data=data, headers=headers)
        print(f"状态码: {response.status_code}")
        
        if response.status_code == 200:
            token = response.json().get("access_token")
            print(f"[OK] 登录成功，token: {token[:50]}...")
        else:
            print(f"[ERROR] 登录失败: {response.text}")
            return None
    except Exception as e:
        print(f"[ERROR] 异常: {e}")
        return None
    
    # 2. 获取当前用户信息
    print("\n[步骤 2] 获取当前用户信息 (GET /auth/me)")
    print("-" * 40)
    
    url = f"{BASE_URL}/auth/me"
    headers = {
        "Authorization": f"Bearer {token}"
    }
    
    try:
        response = requests.get(url, headers=headers)
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.text[:1000]}")
        
        if response.status_code == 200:
            user_info = response.json()
            print(f"[OK] 用户信息获取成功")
            print(f"  - ID: {user_info.get('id')}")
            print(f"  - 用户名: {user_info.get('username')}")
            print(f"  - 管理员: {user_info.get('is_admin')}")
        else:
            print(f"[ERROR] 获取用户信息失败")
    except Exception as e:
        print(f"[ERROR] 异常: {e}")
    
    # 3. 获取统计数据
    print("\n[步骤 3] 获取统计数据 (GET /stats)")
    print("-" * 40)
    
    url = f"{BASE_URL}/stats"
    
    try:
        response = requests.get(url, headers=headers)
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.text[:1000]}")
        
        if response.status_code == 200:
            print(f"[OK] 统计数据获取成功")
        else:
            print(f"[ERROR] 获取统计数据失败")
    except Exception as e:
        print(f"[ERROR] 异常: {e}")
    
    # 4. 创建产品
    print("\n[步骤 4] 创建产品 (POST /products)")
    print("-" * 40)
    
    url = f"{BASE_URL}/products"
    headers["Content-Type"] = "application/json"
    product_data = {
        "name": "完整测试商品",
        "image_url": "https://example.com/test2.jpg",
        "description": "完整流程测试",
        "price": 59.99,
        "original_price": 79.99,
        "stock": 50,
        "category": "猫粮",
        "is_featured": 0,
        "is_active": 1
    }
    
    try:
        print(f"请求数据: {json.dumps(product_data, indent=2, ensure_ascii=False)}")
        
        response = requests.post(url, json=product_data, headers=headers)
        print(f"\n状态码: {response.status_code}")
        print(f"响应: {response.text[:1000]}")
        
        if response.status_code == 201:
            print(f"[OK] 产品创建成功")
            product = response.json()
            print(f"  - ID: {product.get('id')}")
            print(f"  - 名称: {product.get('name')}")
        else:
            print(f"[ERROR] 产品创建失败")
    except Exception as e:
        print(f"[ERROR] 异常: {e}")
        import traceback
        traceback.print_exc()
    
    # 5. 获取产品列表验证
    print("\n[步骤 5] 获取产品列表验证")
    print("-" * 40)
    
    url = f"{BASE_URL}/products"
    
    try:
        response = requests.get(url, headers=headers)
        print(f"状态码: {response.status_code}")
        
        if response.status_code == 200:
            products = response.json()
            print(f"[OK] 产品数量: {len(products)}")
            for p in products[-3:]:
                print(f"  - ID: {p.get('id')}, 名称: {p.get('name')}, 分类: {p.get('category')}")
        else:
            print(f"响应: {response.text[:500]}")
    except Exception as e:
        print(f"[ERROR] 异常: {e}")
    
    return token


if __name__ == "__main__":
    test_full_auth_flow()
