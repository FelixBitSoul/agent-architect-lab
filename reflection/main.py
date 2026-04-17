#!/usr/bin/env python3
# Reflection模式实现 - 基于Reflexion论文优化

import os
import sys
import json
from datetime import datetime
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain
from pydantic import BaseModel, Field
from typing import List, Optional

# 加载环境变量
load_dotenv()

# 确保API密钥已配置
if not os.getenv('OPENAI_API_KEY'):
    print("错误: 请配置OPENAI_API_KEY环境变量")
    sys.exit(1)

# 数据模型
class ReflectionResult(BaseModel):
    """反思结果"""
    strengths: List[str] = Field(description="优点列表")
    weaknesses: List[str] = Field(description="缺点列表")
    improvements: List[str] = Field(description="改进建议列表")
    confidence: float = Field(description="对答案质量的信心度 (0-1)")

class EpisodicMemory(BaseModel):
    """情景记忆"""
    task: str = Field(description="任务描述")
    initial_answer: str = Field(description="初始答案")
    reflections: List[ReflectionResult] = Field(description="反思结果列表")
    final_answer: str = Field(description="最终答案")
    timestamp: str = Field(description="时间戳")

# Reflection Agent类
class ReflectionAgent:
    def __init__(self):
        self.llm = ChatOpenAI(
            model="gpt-4o-mini",
            base_url=os.getenv("OPENAI_API_BASE", "https://api.openai.com/v1"),
            api_key=os.getenv("OPENAI_API_KEY")
        )
        self.memory = []
        self.episodic_memory = []
        self.max_iterations = 5
        self.min_confidence = 0.85
    
    def add_to_memory(self, content):
        """添加到记忆"""
        self.memory.append({
            "timestamp": datetime.now().isoformat(),
            "content": content
        })
        # 限制记忆长度
        if len(self.memory) > 30:
            self.memory = self.memory[-30:]
    
    def add_to_episodic_memory(self, task, initial_answer, reflections, final_answer):
        """添加到情景记忆"""
        episode = EpisodicMemory(
            task=task,
            initial_answer=initial_answer,
            reflections=reflections,
            final_answer=final_answer,
            timestamp=datetime.now().isoformat()
        )
        self.episodic_memory.append(episode)
        # 限制情景记忆长度
        if len(self.episodic_memory) > 10:
            self.episodic_memory = self.episodic_memory[-10:]
    
    def get_memory_summary(self):
        """获取记忆摘要"""
        if not self.memory:
            return "无历史记录"
        summaries = [f"[{item['timestamp']}] {item['content'][:100]}..." for item in self.memory[-8:]]
        return "\n".join(summaries)
    
    def get_relevant_episodes(self, task):
        """获取相关的情景记忆"""
        relevant_episodes = []
        for episode in self.episodic_memory:
            if any(keyword in task.lower() for keyword in episode.task.lower().split()):
                relevant_episodes.append(episode)
        return relevant_episodes[:3]  # 只返回最近的3个相关记忆
    
    def generate_initial(self, task):
        """生成初始答案"""
        # 获取相关的情景记忆
        relevant_episodes = self.get_relevant_episodes(task)
        episode_context = """
相关历史任务:
"""
        if relevant_episodes:
            for i, episode in enumerate(relevant_episodes, 1):
                episode_context += f"\n{i}. 任务: {episode.task[:100]}...\n"
                episode_context += f"   关键改进: {', '.join(episode.reflections[-1].improvements[:2]) if episode.reflections else '无'}\n"
        else:
            episode_context += "无"
        
        prompt = PromptTemplate(
            input_variables=["task", "memory", "episode_context"],
            template="""
你是一个使用Reflection模式的智能Agent，需要先生成初始答案，然后通过反思和迭代来改进它。

当前任务:
{task}

记忆:
{memory}

相关历史任务:
{episode_context}

请生成一个详细、全面的初始答案，参考历史任务的改进经验。
"""
        )
        
        chain = LLMChain(llm=self.llm, prompt=prompt)
        initial_answer = chain.run(
            task=task,
            memory=self.get_memory_summary(),
            episode_context=episode_context
        )
        
        return initial_answer
    
    def reflect(self, task, current_answer, previous_reflections=[]):
        """反思当前答案"""
        template = """
你是一个使用Reflection模式的智能Agent，需要反思当前答案并找出改进空间。

当前任务:
{task}

当前答案:
{current_answer}

之前的反思:
{previous_reflections}

请从以下维度反思这个答案：
1. 内容的完整性和准确性 - 是否覆盖了所有关键点，信息是否正确
2. 逻辑的连贯性和合理性 - 论证是否有逻辑，结构是否清晰
3. 表达的清晰性和流畅性 - 语言是否简洁明了，易于理解
4. 信息的时效性和相关性 - 信息是否最新，是否与任务相关
5. 深度和洞察力 - 是否有深入的分析和独特的见解
6. 格式和组织 - 结构是否合理，排版是否清晰

请以JSON格式输出你的反思：
{{
  "strengths": ["优点1", "优点2"],
  "weaknesses": ["缺点1", "缺点2"],
  "improvements": ["改进建议1", "改进建议2"],
  "confidence": 0.0
}}

其中confidence是你对当前答案质量的信心度，范围0-1，0表示质量很差，1表示质量完美。
"""
        prompt = PromptTemplate(
            input_variables=["task", "current_answer", "previous_reflections"],
            template=template
        )
        
        chain = LLMChain(llm=self.llm, prompt=prompt)
        response = chain.run(
            task=task,
            current_answer=current_answer,
            previous_reflections="\n".join([f"迭代 {i+1}: {json.dumps(r.dict(), ensure_ascii=False)}" for i, r in enumerate(previous_reflections)])
        )
        
        try:
            reflection = json.loads(response)
            return ReflectionResult(**reflection)
        except Exception:
            return ReflectionResult(
                strengths=[],
                weaknesses=[],
                improvements=[],
                confidence=0.5
            )
    
    def improve(self, task, current_answer, reflection, previous_answers=[]):
        """根据反思改进答案"""
        prompt = PromptTemplate(
            input_variables=["task", "current_answer", "reflection", "previous_answers"],
            template="""
你是一个使用Reflection模式的智能Agent，需要根据反思结果改进当前答案。

当前任务:
{task}

当前答案:
{current_answer}

反思结果:
{reflection}

之前的答案版本:
{previous_answers}

请根据反思结果，生成一个改进后的答案，确保：
1. 解决了所有指出的问题
2. 采纳了所有合理的改进建议
3. 保持了原答案的优点
4. 整体质量有明显提升
5. 避免重复之前版本的错误

改进后的答案应该更加全面、准确、逻辑清晰，并且符合任务的要求。
"""
        )
        
        chain = LLMChain(llm=self.llm, prompt=prompt)
        improved_answer = chain.run(
            task=task,
            current_answer=current_answer,
            reflection=json.dumps(reflection.dict(), ensure_ascii=False),
            previous_answers="\n--- 之前版本 ---".join(previous_answers)
        )
        
        return improved_answer
    
    def process_task(self, task):
        """处理任务的主流程"""
        print(f"\n=== Reflection模式处理任务: {task} ===")
        print("=" * 80)
        
        # 添加任务到记忆
        self.add_to_memory(f"任务: {task}")
        
        # 生成初始答案
        print("生成初始答案...")
        initial_answer = self.generate_initial(task)
        print(f"初始答案: {initial_answer[:200]}...")
        
        current_answer = initial_answer
        previous_answers = [initial_answer]
        reflections = []
        
        # 迭代反思和改进
        for i in range(self.max_iterations):
            print(f"\n--- 迭代 {i + 1} ---")
            
            # 反思当前答案
            print("反思当前答案...")
            reflection = self.reflect(task, current_answer, reflections)
            print(f"反思结果: {json.dumps(reflection.dict(), indent=2, ensure_ascii=False)}")
            reflections.append(reflection)
            
            # 检查是否需要进一步改进
            if reflection.confidence >= self.min_confidence:
                print(f"答案质量达到满意水平 (信心度: {reflection.confidence:.2f})，停止迭代。")
                break
            
            # 检查是否有改进空间
            if not reflection.weaknesses and not reflection.improvements:
                print("没有发现明显的改进空间，停止迭代。")
                break
            
            # 改进答案
            print("改进答案...")
            improved_answer = self.improve(task, current_answer, reflection, previous_answers)
            print(f"改进后的答案: {improved_answer[:200]}...")
            
            # 检查是否有实质性改进
            if improved_answer == current_answer:
                print("答案没有实质性改进，停止迭代。")
                break
            
            current_answer = improved_answer
            previous_answers.append(improved_answer)
        
        # 添加到情景记忆
        self.add_to_episodic_memory(task, initial_answer, reflections, current_answer)
        
        # 添加结果到记忆
        self.add_to_memory(f"结果: {current_answer[:100]}...")
        
        print("\n=== 最终答案 ===")
        print(current_answer)
        return current_answer

# 主函数
def main():
    print("Reflection模式示例")
    print("=" * 50)
    print("核心优势: 输出质量高，错误率低")
    print("主要局限: 迭代次数多，耗时较长")
    print("最佳适用场景: 高精度要求的内容创作")
    print("=" * 50)
    
    agent = ReflectionAgent()
    
    # 示例任务
    tasks = [
        "写一篇关于2026年AI发展趋势的详细分析报告",
        "为一家科技公司撰写一份产品上市策略",
        "写一篇关于如何提高团队协作效率的文章"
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
