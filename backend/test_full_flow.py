import requests
import json

BASE_URL = "http://localhost:8000/api"

def test_login():
    print("=" * 60)
    print("测试 1: 登录获取 token")
    print("=" * 60)
    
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
        
        print(f"请求 URL: {url}")
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.text[:500]}")
        
        if response.status_code == 200:
            token = response.json().get("access_token")
            print(f"\n[OK] 登录成功!")
            print(f"Token: {token[:50]}...")
            return token
        else:
            print(f"\n[ERROR] 登录失败")
            return None
            
    except Exception as e:
        print(f"\n[ERROR] 错误: {e}")
        return None


def test_create_product(token):
    print("\n" + "=" * 60)
    print("测试 2: 使用 token 创建产品")
    print("=" * 60)
    
    url = f"{BASE_URL}/products"
    
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    product_data = {
        "name": "测试商品",
        "image_url": "https://example.com/test.jpg",
        "description": "这是一个测试商品",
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
        print(f"Authorization: Bearer {token[:30]}...")
        
        response = requests.post(url, json=product_data, headers=headers)
        
        print(f"\n状态码: {response.status_code}")
        print(f"响应: {response.text[:1000]}")
        
        if response.status_code == 201:
            print("\n[OK] 产品创建成功!")
            return response.json()
        else:
            print(f"\n[ERROR] 产品创建失败")
            return None
            
    except Exception as e:
        print(f"\n[ERROR] 错误: {e}")
        import traceback
        traceback.print_exc()
        return None


def test_get_products(token):
    print("\n" + "=" * 60)
    print("测试 3: 获取产品列表验证")
    print("=" * 60)
    
    url = f"{BASE_URL}/products"
    
    headers = {
        "Authorization": f"Bearer {token}"
    }
    
    try:
        response = requests.get(url, headers=headers)
        
        print(f"请求 URL: {url}")
        print(f"状态码: {response.status_code}")
        
        if response.status_code == 200:
            products = response.json()
            print(f"产品数量: {len(products)}")
            for p in products[-3:]:  # 显示最后3个
                print(f"  - ID: {p.get('id')}, 名称: {p.get('name')}, 分类: {p.get('category')}")
            return products
        else:
            print(f"响应: {response.text[:500]}")
            return None
            
    except Exception as e:
        print(f"\n[ERROR] 错误: {e}")
        return None


if __name__ == "__main__":
    token = test_login()
    if token:
        test_create_product(token)
        test_get_products(token)
