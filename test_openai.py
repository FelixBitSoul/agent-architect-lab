#!/usr/bin/env python3
import os
from dotenv import load_dotenv
import openai

# 加载环境变量
load_dotenv()

# 配置OpenAI客户端
openai.api_key = os.getenv("OPENAI_API_KEY")
openai.api_base = os.getenv("OPENAI_API_BASE", "https://api.openai.com/v1")

print("测试OpenAI API连接...")
try:
    # 发送一个简单的测试请求
    response = openai.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "user", "content": "Hello, how are you?"}
        ]
    )
    print("API连接成功!")
    print("响应:", response.choices[0].message.content)
except Exception as e:
    print("API连接失败:", str(e))
