import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_login():
    print("测试登录 API...")
    
    response = client.post(
        "/api/auth/login",
        data={
            "username": "admin",
            "password": "admin123"
        },
        headers={
            "Content-Type": "application/x-www-form-urlencoded"
        }
    )
    
    print(f"状态码: {response.status_code}")
    print(f"响应: {response.json()}")
    
    if response.status_code == 200:
        print("登录成功!")
        return response.json()
    else:
        print(f"登录失败: {response.json()}")
        return None

if __name__ == "__main__":
    test_login()
