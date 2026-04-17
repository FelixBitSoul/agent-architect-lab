#!/usr/bin/env python3
# ReAct模式实现 - 基于原始论文优化

import os
import sys
import json
from datetime import datetime
from dotenv import load_dotenv
import requests
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain
from langchain_core.tools import Tool

# 加载环境变量
load_dotenv()

# 确保API密钥已配置
if not os.getenv('OPENAI_API_KEY'):
    print("错误: 请配置OPENAI_API_KEY环境变量")
    sys.exit(1)

# 工具函数
def web_search(query):
    """网络搜索工具"""
    try:
        from duckduckgo_search import DDGS
        with DDGS() as ddgs:
            results = ddgs.text(query, max_results=3)
            return json.dumps(results, ensure_ascii=False, indent=2)
    except Exception as e:
        return f"搜索失败: {str(e)}"

def code_execution(code):
    """代码执行工具"""
    try:
        import subprocess
        # 创建临时Python文件
        with open("temp_code.py", "w") as f:
            f.write(code)
        # 执行代码
        result = subprocess.run(
            [sys.executable, "temp_code.py"],
            capture_output=True,
            text=True,
            timeout=30
        )
        # 清理临时文件
        if os.path.exists("temp_code.py"):
            os.remove("temp_code.py")
        # 返回执行结果
        return f"标准输出:\n{result.stdout}\n标准错误:\n{result.stderr}\n退出码: {result.returncode}"
    except Exception as e:
        return f"代码执行失败: {str(e)}"

def calculate(expression):
    """计算工具"""
    try:
        result = eval(expression)
        return f"计算结果: {result}"
    except Exception as e:
        return f"计算失败: {str(e)}"

def file_write(filename, content):
    """文件写入工具"""
    try:
        with open(filename, "w", encoding="utf-8") as f:
            f.write(content)
        return f"文件 {filename} 写入成功"
    except Exception as e:
        return f"文件写入失败: {str(e)}"

def file_read(filename):
    """文件读取工具"""
    try:
        with open(filename, "r", encoding="utf-8") as f:
            content = f.read()
        return content
    except Exception as e:
        return f"文件读取失败: {str(e)}"

# 工具定义
tools = {
    "web_search": {
        "name": "web_search",
        "description": "使用网络搜索获取最新信息，参数: query (搜索查询词)",
        "function": web_search
    },
    "code_execution": {
        "name": "code_execution",
        "description": "执行Python代码，参数: code (Python代码)",
        "function": code_execution
    },
    "calculate": {
        "name": "calculate",
        "description": "计算数学表达式，参数: expression (数学表达式)",
        "function": calculate
    },
    "file_write": {
        "name": "file_write",
        "description": "写入文件，参数: filename (文件名), content (文件内容)",
        "function": file_write
    },
    "file_read": {
        "name": "file_read",
        "description": "读取文件，参数: filename (文件名)",
        "function": file_read
    }
}

# ReAct Agent类
class ReActAgent:
    def __init__(self):
        # 配置API参数
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.api_base = os.getenv("OPENAI_API_BASE", "https://api.openai.com/v1")
        
        self.memory = []
        self.max_steps = 15
        #  Few-shot示例，基于原始论文
        self.few_shot_examples = [
            {
                "task": "搜索2026年AI发展趋势",
                "trajectory": [
                    "思考: 我需要搜索2026年AI发展趋势以获取最新信息",
                    "行动: web_search {\"query\": \"2026年AI发展趋势\"}",
                    "观察: {\"title\": \"2026年AI发展趋势\", \"snippet\": \"2026年AI将在多个领域取得突破，包括Agentic AI、多模态能力、边缘AI等\"}",
                    "思考: 我已经获取了2026年AI发展趋势的信息，可以总结给用户",
                    "行动: finish",
                    "观察: 任务完成"
                ]
            },
            {
                "task": "计算1到100的和",
                "trajectory": [
                    "思考: 我需要计算1到100的和，可以使用数学公式或编写代码",
                    "行动: calculate {\"expression\": \"sum(range(1, 101))\"}",
                    "观察: 计算结果: 5050",
                    "思考: 我已经得到了计算结果，可以告诉用户",
                    "行动: finish",
                    "观察: 任务完成"
                ]
            }
        ]
    
    def add_to_memory(self, content):
        """添加到记忆"""
        self.memory.append({
            "timestamp": datetime.now().isoformat(),
            "content": content
        })
        # 限制记忆长度
        if len(self.memory) > 30:
            self.memory = self.memory[-30:]
    
    def get_memory_summary(self):
        """获取记忆摘要"""
        if not self.memory:
            return "无历史记录"
        summaries = [f"[{item['timestamp']}] {item['content'][:100]}..." for item in self.memory[-8:]]
        return "\n".join(summaries)
    
    def get_tool_descriptions(self):
        """获取工具描述"""
        descriptions = []
        for tool_name, tool in tools.items():
            descriptions.append(f"{tool_name}: {tool['description']}")
        return "\n".join(descriptions)
    
    def get_few_shot_examples(self):
        """获取Few-shot示例"""
        examples = []
        for example in self.few_shot_examples:
            example_str = f"任务: {example['task']}\n"
            example_str += "轨迹:\n" + "\n".join(example['trajectory'])
            examples.append(example_str)
        return "\n\n".join(examples)
    
    def react_step(self, task, history):
        """执行一个ReAct步骤"""
        # 构建提示模板
        template = """
你是一个使用ReAct模式的智能Agent，通过Reason-Act-Observe循环来完成任务。

以下是一些成功的示例：

{examples}

当前任务:
{task}

可用工具:
{tools}

历史记录:
{history}

记忆:
{memory}

请按照以下格式输出你的思考、行动和观察:

思考: [你的思考过程]
行动: [工具名称] [参数JSON] 或 [finish]
观察: [工具执行结果] 或 [任务完成]

注意：
1. 思考应该详细说明你为什么要执行这个行动
2. 行动应该是工具调用或finish（当任务完成时）
3. 观察将由系统自动填充
"""
        
        # 填充提示
        prompt = template.format(
            task=task,
            tools=self.get_tool_descriptions(),
            examples=self.get_few_shot_examples(),
            history=history,
            memory=self.get_memory_summary()
        )
        
        # 使用直接的HTTP请求
        url = f"{self.api_base}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        data = {
            "model": "gpt-4o-mini",
            "messages": [
                {"role": "system", "content": "你是一个使用ReAct模式的智能Agent"},
                {"role": "user", "content": prompt}
            ]
        }
        
        response = requests.post(url, headers=headers, json=data)
        response.raise_for_status()
        result = response.json()
        
        return result["choices"][0]["message"]["content"]
    
    def process_task(self, task):
        """处理任务的主流程"""
        print(f"\n=== ReAct模式处理任务: {task} ===")
        print("=" * 80)
        
        # 添加任务到记忆
        self.add_to_memory(f"任务: {task}")
        
        history = []
        step = 0
        
        while step < self.max_steps:
            print(f"\n--- 步骤 {step + 1} ---")
            
            # 执行ReAct步骤
            react_output = self.react_step(task, "\n".join(history))
            print(react_output)
            
            # 解析输出
            lines = react_output.split("\n")
            thought = ""
            action = ""
            tool_name = ""
            tool_params = {}
            finished = False
            
            for line in lines:
                if line.startswith("思考:"):
                    thought = line[3:].strip()
                elif line.startswith("行动:"):
                    action = line[3:].strip()
                    # 解析工具调用
                    if action:
                        if action == "finish":
                            finished = True
                        else:
                            parts = action.split(" ", 1)
                            if len(parts) == 2:
                                tool_name = parts[0]
                                try:
                                    tool_params = json.loads(parts[1])
                                except:
                                    pass
            
            # 执行工具或完成任务
            observation = ""
            if finished:
                observation = "任务完成"
                print(f"观察: {observation}")
                break
            elif tool_name in tools:
                try:
                    tool = tools[tool_name]
                    observation = tool["function"](**tool_params)
                except Exception as e:
                    observation = f"工具执行失败: {str(e)}"
                print(f"观察: {observation}")
            else:
                observation = "工具不存在"
                print(f"观察: {observation}")
            
            # 更新历史记录
            history.append(f"思考: {thought}")
            history.append(f"行动: {action}")
            history.append(f"观察: {observation}")
            
            step += 1
        
        # 生成最终答案
        template = """
基于以下历史记录，为用户的任务生成最终答案:

任务:
{task}

历史记录:
{history}

请提供一个详细、准确的最终答案，总结整个过程和结果。
"""
        
        # 填充提示
        prompt = template.format(
            task=task,
            history="\n".join(history)
        )
        
        # 使用直接的HTTP请求
        url = f"{self.api_base}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        data = {
            "model": "gpt-4o-mini",
            "messages": [
                {"role": "system", "content": "你是一个总结助手，负责总结任务执行过程和结果"},
                {"role": "user", "content": prompt}
            ]
        }
        
        response = requests.post(url, headers=headers, json=data)
        response.raise_for_status()
        result = response.json()
        
        final_answer = result["choices"][0]["message"]["content"]
        
        # 添加结果到记忆
        self.add_to_memory(f"结果: {final_answer[:100]}...")
        
        print("\n=== 最终答案 ===")
        print(final_answer)
        return final_answer

# 主函数
def main():
    print("ReAct模式示例")
    print("=" * 50)
    print("核心优势: 通用性强，工具调用灵活")
    print("主要局限: 循环次数多，效率较低")
    print("最佳适用场景: 需频繁交互外部环境的任务")
    print("=" * 50)
    
    agent = ReActAgent()
    
    # 示例任务
    tasks = [
        "搜索2026年AI发展趋势，然后计算1到100的和",
        "搜索Python最新版本，然后编写代码打印其特性",
        "搜索今天的天气，然后计算2的10次方"
    ]
    
    for i, task in enumerate(tasks, 1):
        print(f"\n--- 任务 {i}: {task} ---")
        agent.process_task(task)
        print("-" * 80)
    
    # 交互式任务
    print("\n--- 交互式模式 ---")
    print("输入 'exit' 退出")
    while True:
        task = input("请输入任务: ")
        if task.lower() == 'exit':
            break
        agent.process_task(task)

if __name__ == "__main__":
    main()
