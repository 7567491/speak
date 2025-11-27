# AI分析服务模块

基于Kimi API的友商市场活动智能分析系统

## 目录

- [功能特性](#功能特性)
- [快速开始](#快速开始)
- [模块说明](#模块说明)
- [Prompt设计](#prompt设计)
- [使用示例](#使用示例)
- [成本估算](#成本估算)
- [测试](#测试)
- [最佳实践](#最佳实践)

## 功能特性

### 核心功能

1. **人员信息提取** - 从活动新闻中自动提取参与人员的姓名、职位和公司
2. **客户兴趣分析** - 分析客户在多个活动中关注的技术话题,计算兴趣权重
3. **活动趋势分析** - 识别友商活动的时间趋势和技术话题演变
4. **权重算法** - 基于频率和关键词位置的智能权重计算
5. **数据聚合** - 跨多个活动的数据去重、合并和统计

### 技术特性

- **自动重试机制** - API调用失败时自动重试(最多3次,指数退避)
- **速率限制** - 防止超出API配额(每分钟10次请求)
- **智能缓存** - 缓存重复查询结果(默认1小时TTL)
- **错误处理** - 完善的异常处理和日志记录
- **成本跟踪** - 实时追踪Token使用量和成本
- **结构化输出** - 所有分析结果均为JSON格式

## 快速开始

### 安装依赖

```bash
pip install -r requirements.txt
```

### 设置环境变量

```bash
export MOONSHOT_API_KEY="your_api_key_here"
export MOONSHOT_API_BASE="https://api.moonshot.cn/v1"  # 可选
export MOONSHOT_MODEL="moonshot-v1-8k"  # 可选
```

### 基础使用

```python
from ai_service import KimiClient, ActivityAnalyzer

# 1. 创建分析器
analyzer = ActivityAnalyzer()

# 2. 准备活动数据
activities = [
    {
        "title": "AWS云安全峰会2024",
        "content": "华为CTO张明参加,讨论云安全和零信任架构",
        "date": "2024-01-15"
    }
]

# 3. 执行完整分析
result = analyzer.analyze_all(
    activities=activities,
    customer_name="华为",
    competitor_name="AWS"
)

# 4. 查看结果
print(f"参与人员: {result['participants']}")
print(f"兴趣话题: {result['interests']}")
print(f"活动趋势: {result['trends']}")

# 5. 查看成本
cost_info = analyzer.get_analysis_cost()
print(f"成本: {cost_info['estimated_cost_cny']:.4f}元")
```

## 模块说明

### 1. KimiClient (client.py)

Kimi API的封装客户端

**主要功能:**
- `chat()` - 基础对话
- `extract_structured_data()` - 提取结构化数据
- `get_stats()` - 获取统计信息
- `get_estimated_cost()` - 成本估算

**特性:**
- 自动重试(最多3次)
- 速率限制(10次/分钟)
- 缓存机制(1小时TTL)
- Token计数和成本追踪

### 2. PromptTemplates (prompts.py)

精心设计的Prompt模板集合

**模板类型:**
- `participant_extraction()` - 人员信息提取
- `interest_analysis()` - 客户兴趣分析
- `trend_analysis()` - 活动趋势分析
- `activity_summary()` - 单个活动摘要
- `competitor_comparison()` - 多友商对比

### 3. ActivityAnalyzer (analyzer.py)

主分析器,整合AI和本地算法

**组件:**
- `WeightCalculator` - 权重计算器
- `DataAggregator` - 数据聚合器
- `ActivityAnalyzer` - 主分析器

**方法:**
- `extract_participants()` - 提取人员
- `analyze_interests()` - 分析兴趣
- `analyze_trends()` - 分析趋势
- `analyze_all()` - 完整分析

## Prompt设计

### 设计原则

1. **明确性** - 清晰的指令和输出格式要求
2. **结构化** - 要求JSON格式输出,便于解析
3. **引导性** - 提供示例和具体字段说明
4. **鲁棒性** - 处理边界情况(空数据、特殊字符等)

### 人员信息提取Prompt

**目标:** 从新闻中提取参与人员的姓名、职位和公司

**输出格式:**
```json
{
    "participants": [
        {
            "name": "张明",
            "title": "CTO",
            "company": "华为"
        }
    ]
}
```

**权重规则:**
- 只提取明确提到的信息
- 不进行猜测或推断
- 保留完整的姓名和职位

### 客户兴趣分析Prompt

**目标:** 分析客户在多个活动中的技术兴趣,计算权重

**权重计算规则:**
1. 基础权重 = 话题出现次数
2. 标题中出现: 权重 +2
3. 重复提及: 每次 +1

**输出格式:**
```json
{
    "interests": [
        {
            "topic": "云安全",
            "weight": 6.0,
            "frequency": 3,
            "keywords": ["零信任", "加密"],
            "mentioned_in": ["活动1", "活动2"]
        }
    ],
    "summary": "客户主要关注云安全和AI领域"
}
```

### 活动趋势分析Prompt

**目标:** 分析活动的时间趋势和话题演变

**分析维度:**
1. 活动频率变化(月度/季度)
2. 技术话题热度变化
3. 关键时间节点识别
4. 未来趋势预测

**输出格式:**
```json
{
    "activity_frequency": {
        "total_count": 10,
        "time_span": "2024-01-01 至 2024-12-31",
        "monthly_distribution": {
            "2024-01": 2,
            "2024-02": 1
        }
    },
    "topic_trends": [
        {
            "topic": "AI",
            "trend": "上升",
            "change_percentage": 150.0
        }
    ],
    "predictions": ["预测1", "预测2"]
}
```

## 使用示例

### 示例1: 基础对话

```python
from ai_service import KimiClient

client = KimiClient()
result = client.chat("什么是云原生?")
print(result['content'])
```

### 示例2: 人员信息提取

```python
from ai_service import ActivityAnalyzer

analyzer = ActivityAnalyzer()

activities = [{
    "title": "技术峰会",
    "content": "华为CTO张明和架构师李华参加了会议"
}]

participants = analyzer.extract_participants(activities)
# 输出: [{"name": "张明", "title": "CTO"}, {"name": "李华", "title": "架构师"}]
```

### 示例3: 兴趣分析

```python
activities = [
    {"title": "云安全峰会", "content": "讨论零信任和加密"},
    {"title": "AI大会", "content": "机器学习和深度学习"}
]

result = analyzer.analyze_interests(activities, customer_name="华为")
print(result['interests'])  # 按权重排序的兴趣列表
print(result['summary'])    # AI生成的总结
```

### 示例4: 趋势分析

```python
activities = [
    {"date": "2024-01-15", "title": "Q1峰会", "topics": ["AI"]},
    {"date": "2024-06-20", "title": "Q2大会", "topics": ["云安全"]}
]

result = analyzer.analyze_trends(activities, competitor_name="AWS")
print(result['activity_frequency'])  # 活动频率统计
print(result['topic_trends'])       # 话题趋势
```

### 示例5: 完整分析

```python
result = analyzer.analyze_all(
    activities=activities,
    customer_name="华为",
    competitor_name="AWS"
)

# 获取所有分析结果
participants = result['participants']
interests = result['interests']
trends = result['trends']
statistics = result['statistics']
```

更多示例请查看 `examples/basic_usage.py`

## 成本估算

### 定价模型

- **模型:** moonshot-v1-8k
- **价格:** 0.01元 / 1K tokens
- **计费:** 按实际使用的tokens计费(输入+输出)

### 典型场景成本估算

#### 场景1: 单个活动人员提取

- **输入:** ~200 tokens (活动新闻)
- **输出:** ~100 tokens (人员列表)
- **总计:** ~300 tokens
- **成本:** 0.003元

#### 场景2: 5个活动兴趣分析

- **输入:** ~1000 tokens (5个活动内容)
- **输出:** ~300 tokens (兴趣分析结果)
- **总计:** ~1300 tokens
- **成本:** 0.013元

#### 场景3: 完整年度分析

假设分析50个活动:
- **人员提取:** 50 × 300 = 15,000 tokens (0.15元)
- **兴趣分析:** ~2,000 tokens (0.02元)
- **趋势分析:** ~2,000 tokens (0.02元)
- **总成本:** 约 0.19元

### 成本优化策略

1. **启用缓存** - 重复查询使用缓存,节省成本
2. **批量处理** - 合并多个活动一次分析
3. **降低温度** - 使用较低的temperature值(0.1-0.3)减少输出随机性
4. **精简内容** - 只传递必要的活动内容

### 实时成本追踪

```python
# 获取成本信息
cost_info = analyzer.get_analysis_cost()

print(f"总Token数: {cost_info['total_tokens']}")
print(f"估算成本: {cost_info['estimated_cost_cny']:.4f}元")
print(f"请求次数: {cost_info['request_count']}")
print(f"缓存命中率: {cost_info['cache_hit_rate']*100:.1f}%")
```

## 测试

### 运行测试

```bash
# 运行所有测试
pytest

# 运行特定测试文件
pytest tests/test_client.py
pytest tests/test_analyzer.py
pytest tests/test_prompts.py

# 显示覆盖率
pytest --cov=. --cov-report=html

# 查看详细输出
pytest -v --tb=short
```

### 测试覆盖率

- **总体覆盖率:** 89%
- **KimiClient:** 80%
- **ActivityAnalyzer:** 87%
- **PromptTemplates:** 54% (主要是辅助方法)

### 测试类型

1. **单元测试** - 使用mock模拟API调用
2. **集成测试** - 测试完整分析流程
3. **边界测试** - 空数据、特殊字符、错误处理

## 最佳实践

### 1. API Key管理

```python
# ✅ 推荐: 使用环境变量
import os
api_key = os.getenv('MOONSHOT_API_KEY')

# ❌ 不推荐: 硬编码
api_key = "sk-xxx"  # 不要这样做!
```

### 2. 错误处理

```python
from ai_service import KimiAPIError, RateLimitError

try:
    result = analyzer.analyze_all(activities)
except RateLimitError:
    print("速率限制,请稍后重试")
except KimiAPIError as e:
    print(f"API错误: {e}")
```

### 3. 使用缓存

```python
# 启用缓存
analyzer = ActivityAnalyzer()

# 第一次调用
result1 = analyzer.analyze_interests(activities, use_cache=True)

# 第二次调用相同数据(使用缓存,不消耗tokens)
result2 = analyzer.analyze_interests(activities, use_cache=True)

# 清空缓存
analyzer.clear_cache()
```

### 4. 批量处理

```python
# ✅ 推荐: 批量分析
all_activities = load_all_activities()  # 50个活动
result = analyzer.analyze_all(all_activities)

# ❌ 不推荐: 逐个分析
for activity in all_activities:
    result = analyzer.analyze_all([activity])  # 浪费API调用
```

### 5. 成本控制

```python
# 设置成本阈值
MAX_COST = 1.0  # 1元

analyzer = ActivityAnalyzer()
activities_batch = get_next_batch()

# 检查当前成本
current_cost = analyzer.get_analysis_cost()['estimated_cost_cny']

if current_cost < MAX_COST:
    result = analyzer.analyze_all(activities_batch)
else:
    print("成本已达上限,暂停分析")
```

### 6. 日志记录

```python
import logging

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# 日志会自动记录:
# - API调用
# - 缓存命中
# - 错误信息
# - Token使用
```

### 7. 温度参数选择

```python
# 人员提取 - 低温度(准确性优先)
result = client.extract_structured_data(
    content=news,
    instruction=prompt,
    temperature=0.1
)

# 趋势预测 - 中等温度(创造性和准确性平衡)
result = client.chat(
    content=prompt,
    temperature=0.3
)
```

## 项目结构

```
ai_service/
├── __init__.py          # 模块导出
├── client.py            # Kimi API客户端
├── prompts.py           # Prompt模板
├── analyzer.py          # 活动分析器
├── tests/               # 测试文件
│   ├── __init__.py
│   ├── test_client.py
│   ├── test_prompts.py
│   └── test_analyzer.py
├── examples/            # 使用示例
│   └── basic_usage.py
├── pytest.ini           # pytest配置
└── README.md           # 本文档
```

## 依赖项

```
requests>=2.31.0
pytest>=7.4.0
pytest-mock>=3.12.0
pytest-cov>=4.1.0
```

## 许可证

内部项目,仅供AK公司使用

## 联系方式

如有问题,请联系开发团队

---

**版本:** 0.1.0
**更新日期:** 2025-11-20
**作者:** AI Team
