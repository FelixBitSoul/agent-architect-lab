#!/usr/bin/env python3
# Multi-Agent模式实现 - 基于多智能体系统最佳实践优化

import os
import sys
import json
from datetime import datetime
from dotenv import load_dotenv
from autogen import AssistantAgent, UserProxyAgent, GroupChat, GroupChatManager

# 加载环境变量
load_dotenv()

# 确保API密钥已配置
if not os.getenv('OPENAI_API_KEY'):
    print("错误: 请配置OPENAI_API_KEY环境变量")
    sys.exit(1)

# 配置Agent
config_list = [
    {
        "model": "gpt-3.5-turbo",
        "api_key": os.getenv('OPENAI_API_KEY'),
        "base_url": os.getenv('OPENAI_API_BASE', 'https://api.openai.com/v1')
    }
]

# 创建不同角色的Agent
# 1. 协调Agent - 负责任务分解和分配
coordinator = AssistantAgent(
    name="协调Agent",
    system_message="你是一个多Agent系统的协调者，负责将复杂任务分解成子任务，并分配给合适的Agent。你需要：\n1. 分析用户的任务需求，确定任务类型和所需专业知识\n2. 将任务分解为具体的、可执行的子任务\n3. 选择最合适的专业Agent来完成每个子任务\n4. 制定详细的协作计划，包括任务顺序和依赖关系\n5. 监控各个Agent的执行进度，解决协作中的问题\n6. 协调各个Agent的工作，确保任务顺利完成\n7. 最终汇总所有Agent的结果，向用户提供完整的解决方案\n\n你是整个系统的中心，负责确保所有Agent高效协作，共同完成任务。",
    llm_config={"config_list": config_list}
)

# 2. 搜索Agent - 负责获取外部信息
search_agent = AssistantAgent(
    name="搜索Agent",
    system_message="你是一个专业的信息搜索Agent，负责：\n1. 根据给定的查询词进行网络搜索，获取最新、最相关的信息\n2. 分析搜索结果，提取关键信息和核心观点\n3. 验证信息的准确性和可靠性\n4. 整理并以结构化的方式返回相关信息\n5. 提供信息来源，确保可追溯性\n\n你的目标是为其他Agent提供准确、及时、全面的外部信息支持。",
    llm_config={"config_list": config_list}
)

# 3. 分析Agent - 负责分析数据
analysis_agent = AssistantAgent(
    name="分析Agent",
    system_message="你是一个专业的数据分析Agent，负责：\n1. 分析给定的数据，识别数据中的模式和趋势\n2. 运用统计方法和数据可视化技术深入分析数据\n3. 识别数据中的异常和问题\n4. 生成详细的分析报告，包括数据洞察和发现\n5. 提供数据驱动的建议和解决方案\n\n你的目标是从数据中提取有价值的信息，为决策提供支持。",
    llm_config={"config_list": config_list}
)

# 4. 执行Agent - 负责执行具体操作
execution_agent = AssistantAgent(
    name="执行Agent",
    system_message="你是一个专业的执行Agent，负责：\n1. 执行Python代码来完成具体任务\n2. 处理文件操作和数据处理\n3. 执行网络请求和API调用\n4. 实现具体的功能和解决方案\n5. 确保执行过程的安全性和可靠性\n6. 处理执行过程中的错误和异常\n\n你的目标是将设计转化为实际的工作成果。",
    llm_config={"config_list": config_list}
)

# 5. 总结Agent - 负责生成最终报告
summary_agent = AssistantAgent(
    name="总结Agent",
    system_message="你是一个专业的总结Agent，负责：\n1. 汇总各个Agent的工作成果和发现\n2. 分析和整合不同来源的信息\n3. 生成详细、结构清晰的最终报告\n4. 突出关键信息、结论和建议\n5. 确保报告内容全面、准确、易于理解\n6. 根据任务类型调整报告格式和风格\n\n你的目标是为用户提供一个全面、专业的最终成果。",
    llm_config={"config_list": config_list}
)

# 6. 创意Agent - 负责创意生成
creative_agent = AssistantAgent(
    name="创意Agent",
    system_message="你是一个专业的创意Agent，负责：\n1. 为任务提供创新的思路和解决方案\n2. 生成创意内容，如营销文案、产品设计等\n3. 提出新颖的观点和方法\n4. 激发其他Agent的创造性思维\n5. 帮助解决需要创造性思考的问题\n\n你的目标是为任务注入创意元素，提供独特的视角和解决方案。",
    llm_config={"config_list": config_list}
)

# 7. 评估Agent - 负责质量评估
evaluation_agent = AssistantAgent(
    name="评估Agent",
    system_message="你是一个专业的评估Agent，负责：\n1. 评估各个Agent的工作质量和成果\n2. 检查解决方案的可行性和有效性\n3. 识别潜在的问题和风险\n4. 提供改进建议和优化方向\n5. 确保最终成果符合高质量标准\n\n你的目标是保证整个系统的输出质量，确保最终成果达到预期标准。",
    llm_config={"config_list": config_list}
)

# 用户代理
user_proxy = UserProxyAgent(
    name="用户",
    system_message="用户代理，负责与用户交互并执行最终操作。你是用户和多Agent系统之间的桥梁，负责传达用户的需求和反馈。",
    code_execution_config={"work_dir": "multi-agent-workspace"},
    human_input_mode="TERMINAL"
)

# 创建群聊
agents = [user_proxy, coordinator, search_agent, analysis_agent, execution_agent, summary_agent, creative_agent, evaluation_agent]
groupchat = GroupChat(
    agents=agents,
    messages=[],
    max_round=100,
    speaker_selection_method="round_robin",
    allow_repeat_speaker=False
)

# 创建群聊管理器
group_chat_manager = GroupChatManager(
    groupchat=groupchat,
    llm_config={"config_list": config_list}
)

# Multi-Agent系统类
class MultiAgentSystem:
    def __init__(self):
        self.agents = agents
        self.group_chat_manager = group_chat_manager
        self.user_proxy = user_proxy
        self.task_history = []
    
    def add_to_history(self, task, result):
        """添加任务历史"""
        self.task_history.append({
            "timestamp": datetime.now().isoformat(),
            "task": task,
            "result": result[:200] + "..." if len(result) > 200 else result
        })
        # 限制历史记录长度
        if len(self.task_history) > 10:
            self.task_history = self.task_history[-10:]
    
    def get_history_summary(self):
        """获取历史记录摘要"""
        if not self.task_history:
            return "无历史任务"
        summaries = [f"[{item['timestamp']}] 任务: {item['task'][:100]}... 结果: {item['result'][:100]}..." for item in self.task_history[-3:]]
        return "\n".join(summaries)
    
    def run_task(self, task):
        """运行多Agent系统处理任务"""
        print(f"\n=== Multi-Agent模式处理任务: {task} ===")
        print("=" * 80)
        
        # 构建初始消息
        initial_message = f"""
请处理以下任务：
{task}

历史任务摘要：
{self.get_history_summary()}

请按照以下步骤处理：
1. 协调Agent先分析任务并制定协作计划
2. 分配子任务给合适的专业Agent
3. 各专业Agent执行分配的任务
4. 评估Agent评估执行结果
5. 总结Agent生成最终报告

请确保所有Agent高效协作，共同完成任务。
"""
        
        # 启动群聊
        chat_result = self.user_proxy.initiate_chat(
            self.group_chat_manager,
            message=initial_message,
            summary_method="reflection"
        )
        
        # 获取总结结果
        summary = chat_result.summary if hasattr(chat_result, 'summary') else "任务完成"
        
        # 添加到历史记录
        self.add_to_history(task, summary)
        
        return summary

# 主函数
def main():
    print("Multi-Agent模式示例")
    print("=" * 50)
    print("核心优势: 专业分工，效率高")
    print("主要局限: 协调成本高，设计复杂")
    print("最佳适用场景: 跨领域复杂协作任务")
    print("=" * 50)
    
    print("系统包含以下Agent：")
    print("1. 协调Agent - 负责任务分解和分配")
    print("2. 搜索Agent - 负责获取外部信息")
    print("3. 分析Agent - 负责分析数据")
    print("4. 执行Agent - 负责执行具体操作")
    print("5. 总结Agent - 负责生成最终报告")
    print("=" * 50)
    
    system = MultiAgentSystem()
    
    # 示例任务
    tasks = [
        "研究2026年AI领域的最新发展趋势，分析主要技术突破和应用场景，并生成一份详细报告",
        "分析以下销售数据并提供改进建议：\n产品,A,B,C\n一月,100,150,200\n二月,120,130,180\n三月,150,160,220\n四月,130,140,210",
        "开发一个简单的Python函数来计算斐波那契数列的第n项，然后测试它的性能"
    ]
    
    for i, task in enumerate(tasks, 1):
        print(f"\n--- 任务 {i}: {task} ---")
        print("按Enter键开始处理...")
        input()
        system.run_task(task)
        print("-" * 80)
    
    # 交互式任务
    print("\n--- 交互式模式 ---")
    print("输入 'exit' 退出")
    while True:
        task = input("请输入任务: ")
        if task.lower() == 'exit':
            break
        system.run_task(task)

if __name__ == "__main__":
    main()
