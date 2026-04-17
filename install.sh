#!/bin/bash

# 安装依赖脚本
echo "正在安装Agent模式实现依赖..."

# 创建虚拟环境（如果不存在）
if [ ! -d "venv" ]; then
    echo "创建虚拟环境..."
    python3 -m venv venv
fi

# 激活虚拟环境
echo "激活虚拟环境..."
source venv/bin/activate

# 升级pip
echo "升级pip..."
pip install --upgrade pip

# 安装依赖
echo "安装依赖包..."
pip install -r requirements.txt

# 提示配置环境变量
echo "\n安装完成！请在项目根目录创建 .env 文件，并配置以下环境变量："
echo ""
echo "# OpenAI API密钥"
echo "OPENAI_API_KEY=your_openai_api_key"
echo ""
echo "然后运行各个模式的示例脚本："
echo "- ReAct模式: python react/main.py"
echo "- Plan-and-Execute模式: python plan-and-execute/main.py"
echo "- Reflection模式: python reflection/main.py"
echo "- Multi-Agent模式: python multi-agent/main.py"
echo "- ReWOO模式: python rewoo/main.py"