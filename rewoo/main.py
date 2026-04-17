#!/usr/bin/env python3
# ReWOO模式实现 - 基于原始论文优化

import os
import sys
import json
import concurrent.futures
from datetime import datetime
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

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

def weather_search(location):
    """天气搜索工具"""
    try:
        # 模拟天气搜索
        return f"{location}的天气：晴天，25°C，微风"
    except Exception as e:
        return f"天气搜索失败: {str(e)}"

def file_write(filename, content):
    """文件写入工具"""
    try:
        with open(filename, "w", encoding="utf-8") as f:
            f.write(content)
        return f"文件 {filename} 写入成功"
    except Exception as e:
        return f"文件写入失败: {str(e)}"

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
    "weather_search": {
        "name": "weather_search",
        "description": "搜索指定地点的天气，参数: location (地点)",
        "function": weather_search
    },
    "file_write": {
        "name": "file_write",
        "description": "写入文件，参数: filename (文件名), content (文件内容)",
        "function": file_write
    }
}

# 数据模型
class ToolCall(BaseModel):
    """工具调用"""
    tool: str = Field(description="工具名称")
    params: Dict[str, Any] = Field(description="工具参数")
    reason: str = Field(description="调用理由")
    expected_output: str = Field(description="预期输出")

class ExecutionPlan(BaseModel):
    """执行计划"""
    analysis: str = Field(description="任务分析")
    tool_calls: List[ToolCall] = Field(description="工具调用列表")
    summary_approach: str = Field(description="汇总方法")
    token_estimate: int = Field(description="预估Token消耗")

class ToolResult(BaseModel):
    """工具执行结果"""
    index: int = Field(description="工具调用索引")
    tool: str = Field(description="工具名称")
    params: Dict[str, Any] = Field(description="工具参数")
    reason: str = Field(description="调用理由")
    result: Optional[str] = Field(description="执行结果")
    error: Optional[str] = Field(description="错误信息")
    execution_time: float = Field(description="执行时间(秒)")

# ReWOO Agent类
class ReWOOAgent:
    def __init__(self):
        self.llm = ChatOpenAI(
            model="gpt-4o-mini",
            base_url=os.getenv("OPENAI_API_BASE", "https://api.openai.com/v1"),
            api_key=os.getenv("OPENAI_API_KEY")
        )
        self.memory = []
        self.max_workers = 10  # 增加并行度
        self.execution_history = []  # 执行历史
    
    def add_to_memory(self, content):
        """添加到记忆"""
        self.memory.append({
            "timestamp": datetime.now().isoformat(),
            "content": content
        })
        # 限制记忆长度
        if len(self.memory) > 30:
            self.memory = self.memory[-30:]
    
    def add_to_execution_history(self, task, plan, results, execution_time):
        """添加到执行历史"""
        self.execution_history.append({
            "timestamp": datetime.now().isoformat(),
            "task": task,
            "plan": plan,
            "results": results,
            "execution_time": execution_time
        })
        # 限制历史长度
        if len(self.execution_history) > 10:
            self.execution_history = self.execution_history[-10:]
    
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
    
    def generate_plan(self, task):
        """生成执行计划"""
        template = """
你是一个使用ReWOO模式的智能Agent，需要先制定详细的执行计划，然后并行执行工具调用，最后汇总结果。

ReWOO的核心原则是：
1. 解耦推理和观察 - 在执行工具调用前完成所有推理
2. 并行执行工具调用 - 同时执行多个工具以提高效率
3. 减少Token消耗 - 避免冗余的提示和重复执行

当前任务:
{task}

可用工具:
{tools}

记忆:
{memory}

请为这个任务制定一个详细的执行计划，包括：
1. 详细的任务分析
2. 确定需要调用的工具（尽可能并行）
3. 为每个工具指定具体参数
4. 说明每个工具的调用理由和预期输出
5. 说明如何汇总工具执行结果
6. 预估Token消耗

请以JSON格式输出你的计划：
{{
  "analysis": "详细的任务分析",
  "tool_calls": [
    {{
      "tool": "工具名称",
      "params": {{"参数名": "参数值"}},
      "reason": "调用理由",
      "expected_output": "预期输出"
    }}
  ],
  "summary_approach": "详细的汇总方法",
  "token_estimate": 0
}}
"""
        prompt = PromptTemplate(
            input_variables=["task", "tools", "memory"],
            template=template
        )
        
        chain = LLMChain(llm=self.llm, prompt=prompt)
        response = chain.run(
            task=task,
            tools=self.get_tool_descriptions(),
            memory=self.get_memory_summary()
        )
        
        try:
            plan = json.loads(response)
            return plan
        except Exception as e:
            print(f"计划解析失败: {str(e)}")
            return {
                "analysis": "",
                "tool_calls": [],
                "summary_approach": "",
                "token_estimate": 0
            }
    
    def execute_tools(self, tool_calls):
        """并行执行工具调用"""
        results = []
        
        # 使用线程池并行执行工具调用
        with concurrent.futures.ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # 提交所有工具调用任务
            future_to_tool = {}
            for i, tool_call in enumerate(tool_calls):
                tool_name = tool_call.get("tool")
                params = tool_call.get("params", {})
                
                if tool_name in tools:
                    future = executor.submit(tools[tool_name]["function"], **params)
                    future_to_tool[future] = (i, tool_call)
            
            # 收集执行结果
            for future in concurrent.futures.as_completed(future_to_tool):
                i, tool_call = future_to_tool[future]
                start_time = datetime.now()
                try:
                    result = future.result()
                    execution_time = (datetime.now() - start_time).total_seconds()
                    results.append({
                        "index": i,
                        "tool": tool_call.get("tool"),
                        "params": tool_call.get("params"),
                        "reason": tool_call.get("reason"),
                        "result": result,
                        "execution_time": execution_time
                    })
                except Exception as e:
                    execution_time = (datetime.now() - start_time).total_seconds()
                    results.append({
                        "index": i,
                        "tool": tool_call.get("tool"),
                        "params": tool_call.get("params"),
                        "reason": tool_call.get("reason"),
                        "error": str(e),
                        "execution_time": execution_time
                    })
        
        # 按原始顺序排序结果
        results.sort(key=lambda x: x["index"])
        return results
    
    def summarize_results(self, task, plan, tool_results):
        """汇总工具执行结果"""
        # 构建工具结果摘要
        tool_summaries = []
        for result in tool_results:
            if "error" in result:
                tool_summaries.append(f"{result['tool']} (失败): {result['error']}")
            else:
                result_summary = result['result'][:100] + "..." if len(result['result']) > 100 else result['result']
                tool_summaries.append(f"{result['tool']}: {result_summary}")
        
        prompt = PromptTemplate(
            input_variables=["task", "plan", "tool_summaries", "tool_results"],
            template="""
你是一个使用ReWOO模式的智能Agent，需要根据工具执行结果汇总出最终答案。

当前任务:
{task}

执行计划:
{plan}

工具执行摘要:
{tool_summaries}

详细工具执行结果:
{tool_results}

请根据工具执行结果，按照计划中指定的汇总方法，生成一个详细、准确的最终答案。

注意：
1. 确保答案基于实际的工具执行结果
2. 处理工具执行失败的情况
3. 保持答案的连贯性和逻辑性
4. 突出关键信息和结论
"""
        )
        
        chain = LLMChain(llm=self.llm, prompt=prompt)
        final_answer = chain.run(
            task=task,
            plan=json.dumps(plan, ensure_ascii=False),
            tool_summaries="\n".join(tool_summaries),
            tool_results=json.dumps(tool_results, ensure_ascii=False)
        )
        
        return final_answer
    
    def process_task(self, task):
        """处理任务的主流程"""
        print(f"\n=== ReWOO模式处理任务: {task} ===")
        print("=" * 80)
        
        # 添加任务到记忆
        self.add_to_memory(f"任务: {task}")
        
        # 记录开始时间
        start_time = datetime.now()
        
        # 生成执行计划
        print("生成执行计划...")
        plan = self.generate_plan(task)
        print(f"执行计划: {json.dumps(plan, indent=2, ensure_ascii=False)}")
        
        # 并行执行工具调用
        print("\n并行执行工具调用...")
        tool_results = self.execute_tools(plan.get("tool_calls", []))
        
        for i, result in enumerate(tool_results, 1):
            print(f"\n--- 工具调用 {i}: {result.get('tool')} ---")
            print(f"理由: {result.get('reason')}")
            print(f"执行时间: {result.get('execution_time', 0):.2f}秒")
            if "error" in result:
                print(f"错误: {result.get('error')}")
            else:
                print(f"结果: {result.get('result')}")
        
        # 汇总结果
        print("\n汇总结果...")
        final_answer = self.summarize_results(task, plan, tool_results)
        
        # 计算总执行时间
        total_execution_time = (datetime.now() - start_time).total_seconds()
        
        # 添加到执行历史
        self.add_to_execution_history(task, plan, tool_results, total_execution_time)
        
        # 添加结果到记忆
        self.add_to_memory(f"结果: {final_answer[:100]}...")
        
        print("\n=== 执行统计 ===")
        print(f"总执行时间: {total_execution_time:.2f}秒")
        print(f"工具调用数量: {len(tool_results)}")
        print(f"预估Token消耗: {plan.get('token_estimate', 0)}")
        
        print("\n=== 最终答案 ===")
        print(final_answer)
        return final_answer

# 主函数
def main():
    print("ReWOO模式示例")
    print("=" * 50)
    print("核心优势: Token消耗少，执行效率高")
    print("主要局限: 推理阶段难度大")
    print("最佳适用场景: 多工具并行调用任务")
    print("=" * 50)
    
    agent = ReWOOAgent()
    
    # 示例任务
    tasks = [
        "搜索北京和上海的天气，同时计算1到100的和，然后编写代码打印结果",
        "搜索2026年Python和JavaScript的发展趋势，同时计算2的10次方和3的5次方",
        "搜索今天的新闻头条，同时计算斐波那契数列的第10项，然后生成一份简报"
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
