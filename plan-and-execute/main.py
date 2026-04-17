#!/usr/bin/env python3
# Plan-and-Execute模式实现 - 基于LangGraph最佳实践优化

import os
import sys
import json
from datetime import datetime
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain
from pydantic import BaseModel, Field
from typing import List, Tuple, Optional, Union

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

def calculate(expression):
    """计算工具"""
    try:
        result = eval(expression)
        return f"计算结果: {result}"
    except Exception as e:
        return f"计算失败: {str(e)}"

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
    "file_write": {
        "name": "file_write",
        "description": "写入文件，参数: filename (文件名), content (文件内容)",
        "function": file_write
    },
    "file_read": {
        "name": "file_read",
        "description": "读取文件，参数: filename (文件名)",
        "function": file_read
    },
    "calculate": {
        "name": "calculate",
        "description": "计算数学表达式，参数: expression (数学表达式)",
        "function": calculate
    }
}

# 数据模型
class Plan(BaseModel):
    """执行计划"""
    steps: List[dict] = Field(description="执行步骤列表")

class StepResult(BaseModel):
    """步骤执行结果"""
    step: str = Field(description="步骤名称")
    result: Optional[str] = Field(description="执行结果")
    error: Optional[str] = Field(description="错误信息")

class ReplanResult(BaseModel):
    """重新规划结果"""
    action: str = Field(description="行动: continue或finish")
    plan: Optional[List[dict]] = Field(description="新的执行计划")

# Plan-and-Execute Agent类
class PlanAndExecuteAgent:
    def __init__(self):
        self.llm = ChatOpenAI(
            model="gpt-4o-mini",
            base_url=os.getenv("OPENAI_API_BASE", "https://api.openai.com/v1"),
            api_key=os.getenv("OPENAI_API_KEY")
        )
        self.memory = []
        self.max_retries = 3
    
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
    
    def create_plan(self, task):
        """创建执行计划"""
        # 简单的模板，避免复杂的嵌套结构
        template = "你是一个智能Agent，需要为任务制定执行计划。任务: {task}，可用工具: {tools}，记忆: {memory}。请以JSON格式输出计划，包含steps数组，每个元素有step、description、tool、params、expected_outcome字段。"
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
        except Exception:
            return {"steps": []}
    
    def execute_step(self, step):
        """执行单个步骤"""
        print(f"\n--- 执行步骤: {step.get('step')} ---")
        print(f"描述: {step.get('description')}")
        print(f"预期结果: {step.get('expected_outcome')}")
        
        tool_name = step.get("tool")
        params = step.get("params", {})
        
        if tool_name in tools:
            try:
                tool = tools[tool_name]
                result = tool["function"](**params)
                print(f"结果: {result}")
                return {
                    "step": step.get("step"),
                    "result": result
                }
            except Exception as e:
                error_msg = f"执行失败: {str(e)}"
                print(error_msg)
                return {
                    "step": step.get("step"),
                    "error": error_msg
                }
        else:
            error_msg = "工具不存在"
            print(error_msg)
            return {
                "step": step.get("step"),
                "error": error_msg
            }
    
    def replan(self, task, original_plan, executed_steps, results):
        """重新规划"""
        prompt = PromptTemplate(
            input_variables=["task", "original_plan", "executed_steps", "results", "tools"],
            template="""
你是一个使用Plan-and-Execute模式的智能Agent，需要根据执行结果重新规划。

当前任务:
{task}

原始计划:
{original_plan}

已执行的步骤:
{executed_steps}

执行结果:
{results}

可用工具:
{tools}

请分析执行结果，决定：
1. 是否需要继续执行剩余步骤
2. 是否需要修改计划
3. 是否可以完成任务

请以JSON格式输出你的决策：
{
  "action": "continue" 或 "finish",
  "plan": [新的执行步骤列表，如果action是continue]
}
"""
        )
        
        chain = LLMChain(llm=self.llm, prompt=prompt)
        response = chain.run(
            task=task,
            original_plan=json.dumps(original_plan, ensure_ascii=False),
            executed_steps=str(executed_steps),
            results=json.dumps(results, ensure_ascii=False),
            tools=self.get_tool_descriptions()
        )
        
        try:
            replan_result = json.loads(response)
            return replan_result
        except Exception:
            return {"action": "finish"}
    
    def process_task(self, task):
        """处理任务的主流程"""
        print(f"\n=== Plan-and-Execute模式处理任务: {task} ===")
        print("=" * 80)
        
        # 添加任务到记忆
        self.add_to_memory(f"任务: {task}")
        
        # 创建计划
        print("创建执行计划...")
        plan = self.create_plan(task)
        print(f"执行计划: {json.dumps(plan, indent=2, ensure_ascii=False)}")
        
        # 执行计划
        print("\n执行计划...")
        executed_steps = []
        results = []
        current_plan = plan.get("steps", [])
        
        while current_plan:
            # 执行当前计划的第一步
            step = current_plan[0]
            step_result = self.execute_step(step)
            
            # 记录执行结果
            executed_steps.append(step['step'])
            results.append(step_result)
            
            # 移除已执行的步骤
            current_plan = current_plan[1:]
            
            # 检查是否还有剩余步骤
            if current_plan:
                # 重新规划
                print("\n重新规划...")
                replan_result = self.replan(task, plan, executed_steps, results)
                
                if replan_result.get("action") == "finish":
                    print("任务已完成，提前结束")
                    break
                elif replan_result.get("plan"):
                    print("更新执行计划...")
                    current_plan = replan_result.get("plan")
                    print(f"新计划: {json.dumps(current_plan, indent=2, ensure_ascii=False)}")
            else:
                print("计划执行完成")
        
        # 生成最终答案
        template = """
基于以下执行计划和执行结果，为用户的任务生成最终答案:

任务:
{task}

执行计划:
{plan}

执行结果:
{results}

请提供一个详细、准确的最终答案，总结整个执行过程和结果。
"""
        prompt = PromptTemplate(
            input_variables=["task", "plan", "results"],
            template=template
        )
        
        chain = LLMChain(llm=self.llm, prompt=prompt)
        final_answer = chain.run(
            task=task,
            plan=json.dumps(plan, ensure_ascii=False),
            results=json.dumps(results, ensure_ascii=False)
        )
        
        # 添加结果到记忆
        self.add_to_memory(f"结果: {final_answer[:100]}...")
        
        print("\n=== 最终答案 ===")
        print(final_answer)
        return final_answer

# 主函数
def main():
    print("Plan-and-Execute模式示例")
    print("=" * 50)
    print("核心优势: 长任务可控性好，步骤清晰")
    print("主要局限: 计划制定难度大")
    print("最佳适用场景: 步骤明确的复杂任务")
    print("=" * 50)
    
    agent = PlanAndExecuteAgent()
    
    # 示例任务
    tasks = [
        "创建一个Python脚本，实现斐波那契数列计算，然后运行它并保存结果到文件",
        "搜索2026年Python发展趋势，然后生成一份报告并保存到文件",
        "编写一个简单的计算器程序，能够进行加减乘除运算，然后测试它"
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
