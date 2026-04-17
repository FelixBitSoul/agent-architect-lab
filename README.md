# Agent模式实现项目 - 深度优化版

## 项目简介

本项目实现了五种常见的Agent模式，包括ReAct、Plan-and-Execute、Reflection、Multi-Agent和ReWOO。每种模式都基于最新的研究论文和最佳实践进行了深度优化，提供了实际可运行的代码示例，帮助您学习和理解不同Agent模式的设计原理和应用场景。

## 模式列表

### 1. ReAct模式 - 基于原始论文优化
- **核心优势**：通用性强，工具调用灵活，可解释性高
- **主要局限**：循环次数多，效率较低
- **最佳适用场景**：需频繁交互外部环境的任务，如维基百科风格问答、工具调用型Agent
- **实现文件**：`react/main.py`
- **优化亮点**：
  - 添加了Few-shot示例，基于原始论文的成功轨迹
  - 改进了提示模板，更符合ReAct的Reason-Act-Observe循环
  - 增加了更多工具（文件操作等）
  - 强化了记忆管理和轨迹记录

### 2. Plan-and-Execute模式 - 基于LangGraph最佳实践优化
- **核心优势**：长任务可控性好，步骤清晰，可追踪性强
- **主要局限**：计划制定难度大
- **最佳适用场景**：步骤明确的复杂任务，如数据分析、项目管理
- **实现文件**：`plan-and-execute/main.py`
- **优化亮点**：
  - 基于LangGraph的Plan-and-Execute实现
  - 添加了详细的计划生成和重新规划机制
  - 改进了步骤执行和错误处理
  - 实现了执行过程的实时监控和调整

### 3. Reflection模式 - 基于Reflexion论文优化
- **核心优势**：输出质量高，错误率低，持续改进能力强
- **主要局限**：迭代次数多，耗时较长
- **最佳适用场景**：高精度要求的内容创作，如代码生成、报告撰写
- **实现文件**：`reflection/main.py`
- **优化亮点**：
  - 基于Reflexion论文的反思机制
  - 添加了情景记忆（Episodic Memory）
  - 实现了信心度评估和自动停止机制
  - 利用历史经验改进初始答案质量

### 4. Multi-Agent模式 - 基于多智能体系统最佳实践优化
- **核心优势**：专业分工，效率高，协作能力强
- **主要局限**：协调成本高，设计复杂
- **最佳适用场景**：跨领域复杂协作任务，如文档生成、多学科研究
- **实现文件**：`multi-agent/main.py`
- **优化亮点**：
  - 增加了创意Agent和评估Agent
  - 改进了协调机制和任务分配策略
  - 实现了结构化的协作流程
  - 增加了任务历史记录和经验复用

### 5. ReWOO模式 - 基于原始论文优化
- **核心优势**：Token消耗少，执行效率高，并行能力强
- **主要局限**：推理阶段难度大
- **最佳适用场景**：多工具并行调用任务，如多源信息整合、并行数据分析
- **实现文件**：`rewoo/main.py`
- **优化亮点**：
  - 基于ReWOO论文的解耦推理和观察原则
  - 增加了Token消耗预估
  - 提高了并行度和执行效率
  - 添加了详细的执行统计和分析

## 技术实现要点

### 1. ReAct模式
- **核心机制**：Reason-Act-Observe循环
- **关键优化**：Few-shot示例、详细的思考过程、结构化的轨迹记录
- **应用场景**：需要频繁与外部环境交互的任务

### 2. Plan-and-Execute模式
- **核心机制**：先规划后执行，实时调整
- **关键优化**：详细的计划生成、智能重新规划、步骤级执行监控
- **应用场景**：步骤明确的复杂任务，如项目管理、数据分析

### 3. Reflection模式
- **核心机制**：迭代反思和改进
- **关键优化**：情景记忆、信心度评估、历史经验利用
- **应用场景**：高精度要求的内容创作，如代码生成、报告撰写

### 4. Multi-Agent模式
- **核心机制**：专业分工，协作完成
- **关键优化**：更多专业Agent、结构化协作流程、任务历史记录
- **应用场景**：跨领域复杂协作任务，如文档生成、多学科研究

### 5. ReWOO模式
- **核心机制**：解耦推理和观察，并行执行
- **关键优化**：Token消耗预估、高并行度、详细执行统计
- **应用场景**：多工具并行调用任务，如多源信息整合、并行数据分析

## 目录结构

```
agent-architect-lab/
├── react/              # ReAct模式实现
│   └── main.py         # 主脚本
├── plan-and-execute/   # Plan-and-Execute模式实现
│   └── main.py         # 主脚本
├── reflection/         # Reflection模式实现
│   └── main.py         # 主脚本
├── multi-agent/        # Multi-Agent模式实现
│   ├── main.py         # 主脚本
│   └── multi-agent-workspace/  # 工作目录
├── rewoo/              # ReWOO模式实现
│   └── main.py         # 主脚本
├── requirements.txt    # 依赖包配置
├── install.sh          # 安装脚本
├── .env.example        # 环境变量示例
└── README.md           # 项目说明
```

## 环境配置

### 必要条件
- Python 3.8+
- OpenAI API密钥（必须）

### 环境变量配置

1. 复制环境变量示例文件：
   ```bash
   cp .env.example .env
   ```

2. 编辑 `.env` 文件，填入您的API密钥：
   ```
   # OpenAI API密钥
   OPENAI_API_KEY=your_openai_api_key
   ```

## 安装步骤

### 方法一：使用uv包管理器（推荐）

```bash
# 进入项目目录
cd agent-architect-lab

# 创建虚拟环境
uv venv

# 激活虚拟环境
source .venv/bin/activate

# 安装依赖
uv pip install openai==1.37.0 langchain==0.1.20 langchain-openai==0.1.7 langchain-community==0.0.38 autogen==0.11.5 duckduckgo-search==5.3.0 pandas==2.2.0 numpy==1.26.0 requests==2.33.1 beautifulsoup4==4.12.2
```

### 方法二：使用传统pip安装

```bash
# 进入项目目录
cd agent-architect-lab

# 创建虚拟环境
python3 -m venv venv

# 激活虚拟环境
source venv/bin/activate

# 升级pip
pip install --upgrade pip

# 安装依赖
pip install -r requirements.txt
```

## 使用方法

### 1. ReAct模式示例

```bash
# 激活虚拟环境
source venv/bin/activate

# 运行ReAct模式示例
python react/main.py
```

**示例任务**：
- 搜索2026年AI发展趋势，然后计算1到100的和
- 搜索Python最新版本，然后编写代码打印其特性
- 搜索今天的天气，然后计算2的10次方

### 2. Plan-and-Execute模式示例

```bash
# 激活虚拟环境
source venv/bin/activate

# 运行Plan-and-Execute模式示例
python plan-and-execute/main.py
```

**示例任务**：
- 创建一个Python脚本，实现斐波那契数列计算，然后运行它并保存结果到文件
- 搜索2026年Python发展趋势，然后生成一份报告并保存到文件
- 编写一个简单的计算器程序，能够进行加减乘除运算，然后测试它

### 3. Reflection模式示例

```bash
# 激活虚拟环境
source venv/bin/activate

# 运行Reflection模式示例
python reflection/main.py
```

**示例任务**：
- 写一篇关于2026年AI发展趋势的详细分析报告
- 为一家科技公司撰写一份产品上市策略
- 写一篇关于如何提高团队协作效率的文章

### 4. Multi-Agent模式示例

```bash
# 激活虚拟环境
source venv/bin/activate

# 运行Multi-Agent模式示例
python multi-agent/main.py
```

**示例任务**：
- 研究2026年AI领域的最新发展趋势，分析主要技术突破和应用场景
- 分析销售数据并提供改进建议
- 开发一个简单的Python函数并测试性能

### 5. ReWOO模式示例

```bash
# 使用uv直接运行ReWOO模式示例
uv run python rewoo/main.py
```

**示例任务**：
- 搜索北京和上海的天气，同时计算1到100的和，然后编写代码打印结果
- 搜索2026年Python和JavaScript的发展趋势，同时计算2的10次方和3的5次方
- 搜索今天的新闻头条，同时计算斐波那契数列的第10项，然后生成一份简报

## 技术实现要点

### 1. ReAct模式
- 通过Reason-Act-Observe循环来完成任务
- 每一步都进行思考、行动和观察
- 适合需要频繁与外部环境交互的任务

### 2. Plan-and-Execute模式
- 先制定详细的执行计划
- 然后按照计划逐步执行
- 适合步骤明确的复杂任务

### 3. Reflection模式
- 先生成初始答案
- 然后通过多次反思和迭代来改进答案
- 适合对输出质量要求较高的任务

### 4. Multi-Agent模式
- 多个专业Agent协作完成任务
- 包括协调Agent、搜索Agent、分析Agent、执行Agent和总结Agent
- 适合跨领域的复杂协作任务

### 5. ReWOO模式
- 先进行推理，制定执行计划
- 然后并行执行工具调用
- 最后汇总结果
- 适合需要同时调用多个工具的任务

## 注意事项

1. **API密钥安全**：请不要将您的API密钥提交到版本控制系统
2. **资源消耗**：不同模式的资源消耗不同，Multi-Agent模式消耗较大
3. **响应时间**：复杂任务可能需要较长的响应时间
4. **错误处理**：如果遇到API调用失败，请检查网络连接和API密钥配置
5. **数据隐私**：处理敏感数据时请确保符合相关隐私法规

## 扩展建议

1. **添加更多工具**：为各个模式添加更多专业工具
2. **优化性能**：根据不同模式的特点进行性能优化
3. **集成更多LLM**：支持更多的语言模型，如Claude、Gemini等
4. **添加监控和日志**：实现系统监控和详细的日志记录
5. **构建混合模式**：结合不同模式的优点，创建混合Agent架构

## 故障排除

### 常见问题

1. **API密钥错误**
   - 症状：运行时出现API密钥相关错误
   - 解决：检查 `.env` 文件中的API密钥配置

2. **依赖安装失败**
   - 症状：`pip install` 命令失败
   - 解决：确保网络连接正常，尝试使用 `--timeout` 参数

3. **代码执行失败**
   - 症状：代码执行工具运行失败
   - 解决：确保代码语法正确，避免使用危险操作

4. **工具调用失败**
   - 症状：工具调用返回错误信息
   - 解决：检查工具参数是否正确，确保网络连接正常

## 许可证

本项目仅供学习和研究使用。

## 联系方式

如有问题或建议，请联系项目维护者。

---

**祝您学习愉快！** 🚀
