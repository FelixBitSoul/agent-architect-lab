#!/usr/bin/env python3
import os
import json
import requests
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 配置API参数
api_key = os.getenv("OPENAI_API_KEY")
api_base = os.getenv("OPENAI_API_BASE", "https://api.openai.com/v1")

print("测试HTTP API连接...")
try:
    # 发送一个简单的测试请求
    url = f"{api_base}/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    data = {
        "model": "gpt-4o-mini",
        "messages": [
            {"role": "user", "content": "Hello, how are you?"}
        ]
    }
    
    response = requests.post(url, headers=headers, json=data)
    response.raise_for_status()
    result = response.json()
    
    print("API连接成功!")
    print("响应:", result["choices"][0]["message"]["content"])
except Exception as e:
    print("API连接失败:", str(e))
