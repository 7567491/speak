"""
Kimi API客户端封装
支持重试、限流、缓存和错误处理
"""
import os
import time
import json
import hashlib
import logging
from typing import Dict, List, Union, Optional, Any
import requests
from functools import wraps
from datetime import datetime, timedelta

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class KimiAPIError(Exception):
    """Kimi API错误基类"""
    pass


class RateLimitError(KimiAPIError):
    """速率限制错误"""
    pass


class KimiClient:
    """
    Kimi API客户端

    功能:
    - API调用封装
    - 自动重试机制
    - 速率限制
    - 响应缓存
    - Token计数和成本估算
    """

    # 价格: 0.01元/1K tokens
    PRICE_PER_1K_TOKENS = 0.01

    def __init__(
        self,
        api_key: Optional[str] = None,
        api_base: Optional[str] = None,
        model: str = "moonshot-v1-8k",
        max_retries: int = 3,
        timeout: int = 30,
        cache_enabled: bool = True,
        cache_ttl: int = 3600  # 缓存有效期(秒)
    ):
        """
        初始化Kimi客户端

        Args:
            api_key: API密钥,默认从环境变量MOONSHOT_API_KEY读取
            api_base: API基础URL,默认从环境变量MOONSHOT_API_BASE读取
            model: 使用的模型名称
            max_retries: 最大重试次数
            timeout: 请求超时时间(秒)
            cache_enabled: 是否启用缓存
            cache_ttl: 缓存过期时间(秒)
        """
        self.api_key = api_key or os.getenv('MOONSHOT_API_KEY', '')
        self.api_base = api_base or os.getenv(
            'MOONSHOT_API_BASE',
            'https://api.moonshot.cn/v1'
        )
        self.model = model
        self.max_retries = max_retries
        self.timeout = timeout
        self.cache_enabled = cache_enabled
        self.cache_ttl = cache_ttl

        # 统计信息
        self._total_tokens = 0
        self._request_count = 0
        self._cache_hits = 0

        # 缓存存储
        self._cache: Dict[str, Dict[str, Any]] = {}

        # 速率限制 (简单的令牌桶算法)
        self._rate_limit_tokens = 10  # 每分钟请求数
        self._rate_limit_refill_time = time.time()

        if not self.api_key:
            logger.warning("API key not set. Please set MOONSHOT_API_KEY environment variable.")

    def _check_rate_limit(self):
        """检查速率限制"""
        current_time = time.time()

        # 每分钟补充令牌
        if current_time - self._rate_limit_refill_time >= 60:
            self._rate_limit_tokens = 10
            self._rate_limit_refill_time = current_time

        if self._rate_limit_tokens <= 0:
            raise RateLimitError("Rate limit exceeded. Please wait before making more requests.")

        self._rate_limit_tokens -= 1

    def _get_cache_key(self, messages: List[Dict], temperature: float) -> str:
        """生成缓存键"""
        key_data = {
            "messages": messages,
            "temperature": temperature,
            "model": self.model
        }
        key_string = json.dumps(key_data, sort_keys=True, ensure_ascii=False)
        return hashlib.md5(key_string.encode()).hexdigest()

    def _get_from_cache(self, cache_key: str) -> Optional[Dict]:
        """从缓存获取结果"""
        if not self.cache_enabled:
            return None

        if cache_key in self._cache:
            cached_data = self._cache[cache_key]
            # 检查是否过期
            if datetime.now() < cached_data['expires_at']:
                self._cache_hits += 1
                logger.info(f"Cache hit for key: {cache_key[:8]}...")
                return cached_data['data']
            else:
                # 删除过期缓存
                del self._cache[cache_key]

        return None

    def _save_to_cache(self, cache_key: str, data: Dict):
        """保存结果到缓存"""
        if not self.cache_enabled:
            return

        self._cache[cache_key] = {
            'data': data,
            'expires_at': datetime.now() + timedelta(seconds=self.cache_ttl)
        }

    def _make_request(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.3,
        timeout: Optional[int] = None
    ) -> Dict:
        """
        发送API请求

        Args:
            messages: 消息列表
            temperature: 温度参数 (0-1)
            timeout: 超时时间

        Returns:
            API响应数据
        """
        url = f"{self.api_base}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        data = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature
        }

        timeout_value = timeout or self.timeout

        # 执行请求
        response = requests.post(
            url,
            headers=headers,
            json=data,
            timeout=timeout_value
        )

        # 错误处理
        if response.status_code == 429:
            raise RateLimitError(f"Rate limit exceeded: {response.text}")
        elif response.status_code != 200:
            raise KimiAPIError(
                f"API request failed with status {response.status_code}: {response.text}"
            )

        return response.json()

    def chat(
        self,
        content: Optional[str] = None,
        messages: Optional[List[Dict[str, str]]] = None,
        temperature: float = 0.3,
        timeout: Optional[int] = None,
        use_cache: bool = True
    ) -> Dict[str, Any]:
        """
        发送聊天请求

        Args:
            content: 单条消息内容
            messages: 完整的消息列表 (优先使用)
            temperature: 温度参数
            timeout: 超时时间
            use_cache: 是否使用缓存

        Returns:
            包含content和usage的字典
        """
        # 构建消息列表
        if messages is None:
            if content is None:
                raise ValueError("Either 'content' or 'messages' must be provided")
            messages = [{"role": "user", "content": content}]

        # 检查缓存
        cache_key = self._get_cache_key(messages, temperature)
        if use_cache:
            cached_result = self._get_from_cache(cache_key)
            if cached_result:
                return cached_result

        # 检查速率限制
        self._check_rate_limit()

        # 重试逻辑
        last_error = None
        for attempt in range(self.max_retries):
            try:
                logger.info(f"Making API request (attempt {attempt + 1}/{self.max_retries})")

                response_data = self._make_request(messages, temperature, timeout)

                # 提取结果
                result = {
                    "content": response_data["choices"][0]["message"]["content"],
                    "usage": response_data.get("usage", {})
                }

                # 更新统计
                self._total_tokens += result["usage"].get("total_tokens", 0)
                self._request_count += 1

                # 保存到缓存
                if use_cache:
                    self._save_to_cache(cache_key, result)

                logger.info(f"API request successful. Tokens used: {result['usage'].get('total_tokens', 0)}")
                return result

            except RateLimitError:
                # 速率限制错误不重试
                raise
            except Exception as e:
                last_error = e
                if attempt < self.max_retries - 1:
                    wait_time = 2 ** attempt  # 指数退避
                    logger.warning(f"Request failed: {e}. Retrying in {wait_time}s...")
                    time.sleep(wait_time)
                else:
                    logger.error(f"Request failed after {self.max_retries} attempts")

        # 所有重试都失败
        raise KimiAPIError(f"Failed after {self.max_retries} retries: {last_error}")

    def extract_structured_data(
        self,
        content: str,
        instruction: str,
        temperature: float = 0.1,
        use_cache: bool = True
    ) -> Dict[str, Any]:
        """
        提取结构化数据

        Args:
            content: 要分析的内容
            instruction: 提取指令
            temperature: 温度参数 (低温提高准确性)
            use_cache: 是否使用缓存

        Returns:
            提取的结构化数据
        """
        prompt = f"""{instruction}

内容:
{content}

请以JSON格式返回结果,只返回JSON,不要其他说明。
"""

        result = self.chat(
            content=prompt,
            temperature=temperature,
            use_cache=use_cache
        )

        # 提取并解析JSON
        try:
            json_data = self._extract_json(result["content"])
            return json_data
        except ValueError as e:
            logger.error(f"Failed to parse JSON from response: {e}")
            logger.debug(f"Response content: {result['content']}")
            raise

    def _extract_json(self, content: str) -> Dict[str, Any]:
        """
        从文本中提取JSON

        支持的格式:
        - 纯JSON
        - ```json ... ```
        - ``` ... ```

        Args:
            content: 包含JSON的文本

        Returns:
            解析后的JSON数据
        """
        content = content.strip()

        # 尝试提取markdown代码块中的JSON
        if "```json" in content:
            json_str = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            json_str = content.split("```")[1].split("```")[0].strip()
        else:
            json_str = content

        # 解析JSON
        try:
            return json.loads(json_str)
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON format: {e}")

    def get_total_tokens(self) -> int:
        """获取总token使用量"""
        return self._total_tokens

    def get_estimated_cost(self) -> float:
        """
        获取估算成本

        Returns:
            成本(元)
        """
        return (self._total_tokens / 1000) * self.PRICE_PER_1K_TOKENS

    def get_stats(self) -> Dict[str, Any]:
        """
        获取统计信息

        Returns:
            包含请求数、token数、成本、缓存命中率等信息
        """
        cache_hit_rate = 0.0
        if self._request_count > 0:
            cache_hit_rate = self._cache_hits / (self._request_count + self._cache_hits)

        return {
            "request_count": self._request_count,
            "total_tokens": self._total_tokens,
            "estimated_cost": self.get_estimated_cost(),
            "cache_hits": self._cache_hits,
            "cache_hit_rate": cache_hit_rate,
            "cache_size": len(self._cache)
        }

    def clear_cache(self):
        """清空缓存"""
        self._cache.clear()
        logger.info("Cache cleared")

    def reset_stats(self):
        """重置统计信息"""
        self._total_tokens = 0
        self._request_count = 0
        self._cache_hits = 0
        logger.info("Statistics reset")
