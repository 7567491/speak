"""
Kimi API客户端测试
使用mock模拟API调用
"""
import pytest
from unittest.mock import Mock, patch, MagicMock
import json
from ..client import KimiClient, KimiAPIError, RateLimitError


class TestKimiClient:
    """Kimi API客户端测试类"""

    @pytest.fixture
    def client(self):
        """创建测试客户端"""
        return KimiClient(
            api_key="test_api_key",
            api_base="https://api.moonshot.cn/v1",
            model="moonshot-v1-8k"
        )

    @pytest.fixture
    def mock_success_response(self):
        """模拟成功的API响应"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "id": "chatcmpl-123",
            "object": "chat.completion",
            "created": 1677652288,
            "model": "moonshot-v1-8k",
            "choices": [{
                "index": 0,
                "message": {
                    "role": "assistant",
                    "content": "测试回复内容"
                },
                "finish_reason": "stop"
            }],
            "usage": {
                "prompt_tokens": 10,
                "completion_tokens": 20,
                "total_tokens": 30
            }
        }
        return mock_response

    @pytest.fixture
    def mock_structured_response(self):
        """模拟结构化数据响应"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "id": "chatcmpl-456",
            "object": "chat.completion",
            "model": "moonshot-v1-8k",
            "choices": [{
                "message": {
                    "content": json.dumps({
                        "customer": "华为技术有限公司",
                        "participants": [
                            {"name": "张明", "title": "CTO"},
                            {"name": "李华", "title": "云架构师"}
                        ],
                        "interests": ["云安全", "边缘计算", "AI"]
                    }, ensure_ascii=False)
                }
            }],
            "usage": {"total_tokens": 50}
        }
        return mock_response

    def test_client_initialization(self, client):
        """测试客户端初始化"""
        assert client.api_key == "test_api_key"
        assert client.api_base == "https://api.moonshot.cn/v1"
        assert client.model == "moonshot-v1-8k"
        assert client.max_retries == 3
        assert client.timeout == 30

    def test_client_with_env_vars(self):
        """测试从环境变量初始化客户端"""
        with patch.dict('os.environ', {
            'MOONSHOT_API_KEY': 'env_api_key',
            'MOONSHOT_API_BASE': 'https://custom.api.com/v1'
        }):
            client = KimiClient()
            assert client.api_key == 'env_api_key'
            assert client.api_base == 'https://custom.api.com/v1'

    @patch('requests.post')
    def test_chat_success(self, mock_post, client, mock_success_response):
        """测试成功的聊天调用"""
        mock_post.return_value = mock_success_response

        result = client.chat("你好")

        assert result["content"] == "测试回复内容"
        assert result["usage"]["total_tokens"] == 30
        mock_post.assert_called_once()

    @patch('requests.post')
    def test_chat_with_messages(self, mock_post, client, mock_success_response):
        """测试多轮对话"""
        mock_post.return_value = mock_success_response

        messages = [
            {"role": "user", "content": "第一个问题"},
            {"role": "assistant", "content": "第一个回答"},
            {"role": "user", "content": "第二个问题"}
        ]

        result = client.chat(messages=messages)

        assert result["content"] == "测试回复内容"
        call_args = mock_post.call_args
        assert call_args[1]["json"]["messages"] == messages

    @patch('requests.post')
    def test_chat_with_temperature(self, mock_post, client, mock_success_response):
        """测试设置temperature参数"""
        mock_post.return_value = mock_success_response

        result = client.chat("测试", temperature=0.1)

        call_args = mock_post.call_args
        assert call_args[1]["json"]["temperature"] == 0.1

    @patch('requests.post')
    def test_structured_extraction(self, mock_post, client, mock_structured_response):
        """测试结构化数据提取"""
        mock_post.return_value = mock_structured_response

        result = client.extract_structured_data("新闻内容", "提取人员信息")

        assert result["customer"] == "华为技术有限公司"
        assert len(result["participants"]) == 2
        assert result["participants"][0]["name"] == "张明"
        assert "云安全" in result["interests"]

    @patch('requests.post')
    def test_api_error_handling(self, mock_post, client):
        """测试API错误处理"""
        mock_response = Mock()
        mock_response.status_code = 400
        mock_response.text = "Bad Request"
        mock_post.return_value = mock_response

        with pytest.raises(KimiAPIError) as exc_info:
            client.chat("测试")

        assert "400" in str(exc_info.value)
        assert "Bad Request" in str(exc_info.value)

    @patch('requests.post')
    def test_rate_limit_error(self, mock_post, client):
        """测试速率限制错误"""
        mock_response = Mock()
        mock_response.status_code = 429
        mock_response.text = "Rate limit exceeded"
        mock_post.return_value = mock_response

        with pytest.raises(RateLimitError):
            client.chat("测试")

    @patch('requests.post')
    def test_retry_on_failure(self, mock_post, client):
        """测试失败重试机制"""
        # 前两次失败,第三次成功
        mock_fail = Mock()
        mock_fail.status_code = 500
        mock_fail.text = "Internal Server Error"

        mock_success = Mock()
        mock_success.status_code = 200
        mock_success.json.return_value = {
            "choices": [{"message": {"content": "成功"}}],
            "usage": {"total_tokens": 10}
        }

        mock_post.side_effect = [mock_fail, mock_fail, mock_success]

        result = client.chat("测试")
        assert result["content"] == "成功"
        assert mock_post.call_count == 3

    @patch('requests.post')
    def test_max_retries_exceeded(self, mock_post, client):
        """测试超过最大重试次数"""
        mock_response = Mock()
        mock_response.status_code = 500
        mock_response.text = "Server Error"
        mock_post.return_value = mock_response

        with pytest.raises(KimiAPIError):
            client.chat("测试")

        assert mock_post.call_count == 3  # max_retries

    def test_token_counter(self, client):
        """测试token计数功能"""
        assert client.get_total_tokens() == 0

        with patch('requests.post') as mock_post:
            mock_response = Mock()
            mock_response.status_code = 200
            mock_response.json.return_value = {
                "choices": [{"message": {"content": "测试"}}],
                "usage": {"total_tokens": 100}
            }
            mock_post.return_value = mock_response

            client.chat("测试1")
            assert client.get_total_tokens() == 100

            client.chat("测试2")
            assert client.get_total_tokens() == 200

    def test_cost_estimation(self, client):
        """测试成本估算 (0.01元/1K tokens)"""
        with patch('requests.post') as mock_post:
            mock_response = Mock()
            mock_response.status_code = 200
            mock_response.json.return_value = {
                "choices": [{"message": {"content": "测试"}}],
                "usage": {"total_tokens": 5000}
            }
            mock_post.return_value = mock_response

            client.chat("测试")
            cost = client.get_estimated_cost()
            assert cost == 0.05  # 5000 tokens * 0.01元/1000 = 0.05元

    @patch('requests.post')
    def test_timeout_configuration(self, mock_post, client, mock_success_response):
        """测试超时配置"""
        mock_post.return_value = mock_success_response

        client.chat("测试", timeout=60)

        call_args = mock_post.call_args
        assert call_args[1]["timeout"] == 60

    def test_json_extraction_from_markdown(self, client):
        """测试从markdown代码块提取JSON"""
        content = """```json
{
    "customer": "测试公司",
    "data": [1, 2, 3]
}
```"""
        result = client._extract_json(content)
        assert result["customer"] == "测试公司"
        assert result["data"] == [1, 2, 3]

    def test_json_extraction_plain(self, client):
        """测试提取纯JSON"""
        content = '{"customer": "测试公司"}'
        result = client._extract_json(content)
        assert result["customer"] == "测试公司"

    def test_invalid_json_handling(self, client):
        """测试无效JSON处理"""
        content = "这不是JSON格式"
        with pytest.raises(ValueError):
            client._extract_json(content)
