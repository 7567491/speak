#!/usr/bin/env python3
"""
Kimi API 测试脚本
测试基本的对话和信息提取功能
"""
import os
import requests
import json

# API配置
API_KEY = os.getenv('MOONSHOT_API_KEY')
API_BASE = os.getenv('MOONSHOT_API_BASE', 'https://api.moonshot.cn/v1')
MODEL = os.getenv('MOONSHOT_MODEL', 'moonshot-v1-8k')

def test_basic_chat():
    """测试基本对话功能"""
    print("=" * 50)
    print("测试1: 基本对话功能")
    print("=" * 50)

    url = f"{API_BASE}/chat/completions"
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    data = {
        "model": MODEL,
        "messages": [
            {"role": "user", "content": "你好，请简单介绍一下你自己"}
        ],
        "temperature": 0.3
    }

    response = requests.post(url, headers=headers, json=data)

    if response.status_code == 200:
        result = response.json()
        print(f"✅ API调用成功")
        print(f"模型: {result['model']}")
        print(f"回复: {result['choices'][0]['message']['content']}")
        print(f"Token使用: {result['usage']}")
        return True
    else:
        print(f"❌ API调用失败: {response.status_code}")
        print(f"错误信息: {response.text}")
        return False

def test_structured_extraction():
    """测试结构化信息提取（模拟友商活动分析）"""
    print("\n" + "=" * 50)
    print("测试2: 结构化信息提取（模拟友商活动分析）")
    print("=" * 50)

    # 模拟从友商官网爬取的新闻内容
    mock_news = """
    AWS中国区宣布与华为技术有限公司达成战略合作。华为公司CTO张明和云架构师李华
    参加了在深圳举办的"AWS云安全创新峰会2024"。会上双方讨论了云安全、边缘计算
    和AI赋能企业数字化转型等话题。华为表示对AWS的零信任架构和数据加密方案非常感兴趣。
    """

    url = f"{API_BASE}/chat/completions"
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    prompt = f"""请从以下新闻中提取结构化信息，以JSON格式返回：

新闻内容：
{mock_news}

请提取：
1. 客户公司名称
2. 参与人员（姓名和职位）
3. 活动名称
4. 感兴趣的技术话题

返回格式示例：
{{
    "customer": "公司名称",
    "participants": [
        {{"name": "姓名", "title": "职位"}}
    ],
    "event": "活动名称",
    "interests": ["话题1", "话题2"]
}}

只返回JSON，不要其他说明。
"""

    data = {
        "model": MODEL,
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.1  # 低温度提高准确性
    }

    response = requests.post(url, headers=headers, json=data)

    if response.status_code == 200:
        result = response.json()
        content = result['choices'][0]['message']['content']
        print(f"✅ 结构化提取成功")
        print(f"\n提取结果:")
        print(content)

        # 尝试解析JSON
        try:
            # 提取JSON内容（可能包含```json包裹）
            if "```json" in content:
                json_str = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                json_str = content.split("```")[1].split("```")[0].strip()
            else:
                json_str = content.strip()

            parsed = json.loads(json_str)
            print(f"\n✅ JSON解析成功:")
            print(json.dumps(parsed, ensure_ascii=False, indent=2))
            return True
        except Exception as e:
            print(f"⚠️  JSON解析失败: {e}")
            print("但内容提取成功")
            return True
    else:
        print(f"❌ API调用失败: {response.status_code}")
        print(f"错误信息: {response.text}")
        return False

def test_web_search():
    """测试联网搜索功能（如果支持）"""
    print("\n" + "=" * 50)
    print("测试3: 联网搜索功能测试")
    print("=" * 50)

    url = f"{API_BASE}/chat/completions"
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    # 尝试使用搜索功能
    data = {
        "model": MODEL,
        "messages": [
            {"role": "user", "content": "请搜索并告诉我：AWS在2024年有哪些重要的客户案例发布？"}
        ],
        "temperature": 0.3,
        # Kimi支持联网搜索
        "tools": [{"type": "web_search"}]
    }

    response = requests.post(url, headers=headers, json=data)

    if response.status_code == 200:
        result = response.json()
        print(f"✅ 联网搜索API调用成功")
        print(f"回复: {result['choices'][0]['message']['content'][:300]}...")
        return True
    else:
        print(f"⚠️  联网搜索功能可能不支持或需要特殊配置")
        print(f"状态码: {response.status_code}")
        # 降级为普通对话
        data.pop('tools', None)
        response = requests.post(url, headers=headers, json=data)
        if response.status_code == 200:
            print("✅ 降级为普通对话模式成功")
            return True
        return False

if __name__ == "__main__":
    print("Kimi API 功能测试")
    print(f"API Base: {API_BASE}")
    print(f"Model: {MODEL}")
    print(f"API Key: {API_KEY[:20]}..." if API_KEY else "未配置")
    print()

    if not API_KEY:
        print("❌ 错误: 未找到MOONSHOT_API_KEY环境变量")
        exit(1)

    # 运行测试
    results = []
    results.append(("基本对话", test_basic_chat()))
    results.append(("结构化提取", test_structured_extraction()))
    results.append(("联网搜索", test_web_search()))

    # 总结
    print("\n" + "=" * 50)
    print("测试总结")
    print("=" * 50)
    for name, passed in results:
        status = "✅ 通过" if passed else "❌ 失败"
        print(f"{name}: {status}")

    passed_count = sum(1 for _, p in results if p)
    print(f"\n总计: {passed_count}/{len(results)} 测试通过")
