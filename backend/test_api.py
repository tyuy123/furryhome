import requests
import json

BASE_URL = "http://localhost:8000/api"

def test_login():
    print("测试登录 API...")
    print("=" * 50)
    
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
        print(f"响应文本: {response.text[:500]}")
        
        if response.status_code == 200:
            print("\n[SUCCESS] 登录成功!")
            token = response.json().get("access_token")
            print(f"Token: {token[:50]}...")
            return token
        else:
            print(f"\n[ERROR] 登录失败")
            return None
            
    except requests.exceptions.ConnectionError as e:
        print(f"\n[ERROR] 连接失败: {e}")
        return None
    except Exception as e:
        print(f"\n[ERROR] 其他错误: {e}")
        return None


def test_get_categories(token):
    print("\n测试获取分类 API (带 Token)...")
    print("=" * 50)
    
    url = f"{BASE_URL}/categories"
    
    headers = {
        "Authorization": f"Bearer {token}"
    }
    
    try:
        response = requests.get(url, headers=headers)
        
        print(f"请求 URL: {url}")
        print(f"状态码: {response.status_code}")
        print(f"响应文本: {response.text[:1000]}")
        
        if response.status_code == 200:
            print("\n[SUCCESS] 获取分类成功!")
            categories = response.json()
            print(f"分类数量: {len(categories)}")
            for cat in categories:
                print(f"  - {cat.get('name')}")
        else:
            print(f"\n[ERROR] 获取分类失败")
            
    except Exception as e:
        print(f"\n[ERROR] 错误: {e}")
        import traceback
        traceback.print_exc()


def test_get_categories_no_token():
    print("\n测试获取分类 API (不带 Token)...")
    print("=" * 50)
    
    url = f"{BASE_URL}/categories"
    
    try:
        response = requests.get(url)
        
        print(f"请求 URL: {url}")
        print(f"状态码: {response.status_code}")
        print(f"响应文本: {response.text[:1000]}")
        
        if response.status_code == 200:
            print("\n[SUCCESS] 获取分类成功!")
            categories = response.json()
            print(f"分类数量: {len(categories)}")
            for cat in categories:
                print(f"  - {cat.get('name')}")
        else:
            print(f"\n[ERROR] 获取分类失败")
            
    except Exception as e:
        print(f"\n[ERROR] 错误: {e}")


if __name__ == "__main__":
    token = test_login()
    if token:
        test_get_categories_no_token()
        test_get_categories(token)
