from core.config import settings
import httpx
import json
from typing import Optional, Dict, Any, List, Union


class AIClient:
    """
    AI 客户端类，支持多种 Provider 的统一接口调用
    """
    
    def __init__(self, ai_config: Optional[Dict[str, str]] = None):
        """
        初始化 AI 客户端
        
        :param ai_config: AI 配置字典，包含 provider, api_key, base_url, model
        """
        self.provider = ai_config.get("provider") if ai_config else "deepseek"
        self.api_key = ai_config.get("api_key") if ai_config else settings.DEEPSEEK_API_KEY
        self.base_url = ai_config.get("base_url") if ai_config else settings.DEEPSEEK_API_URL
        self.model = ai_config.get("model") if ai_config else "deepseek-chat"
        
        self._validate_config()
    
    def _validate_config(self):
        """验证配置参数"""
        if self.provider == "deepseek":
            if not self.base_url:
                self.base_url = "https://api.deepseek.com/v1/chat/completions"
            if not self.model:
                self.model = "deepseek-chat"
        elif self.provider == "ollama":
            if not self.base_url:
                self.base_url = "http://localhost:11434/api/chat"
            else:
                self.base_url = self._normalize_ollama_url(self.base_url)
            if not self.model:
                self.model = "qwen2:0.5b"
        else:
            raise ValueError(f"不支持的 Provider: {self.provider}")
    
    def _normalize_ollama_url(self, base_url: str) -> str:
        """
        规范化 Ollama 的 Base URL，确保包含正确的 API 路径
        
        :param base_url: 用户填写的 Base URL
        :return: 规范化后的完整 API 地址
        """
        base_url = base_url.rstrip('/')
        
        if base_url.endswith('/api/chat'):
            return base_url
        elif base_url.endswith('/api'):
            return f"{base_url}/chat"
        else:
            return f"{base_url}/api/chat"
    
    def _clean_ollama_response(self, content: str) -> str:
        """
        清理 Ollama 返回的内容，移除 Markdown 代码块格式
        
        :param content: 原始响应内容
        :return: 清理后的纯文本内容
        """
        if not content:
            return content
        
        content = content.strip()
        
        if content.startswith('```json'):
            content = content.replace('```json', '', 1)
        elif content.startswith('```'):
            content = content.replace('```', '', 1)
        
        if content.endswith('```'):
            content = content[:-3]
        
        return content.strip()
    
    async def chat_completion(self, messages: List[Dict[str, str]], temperature: float = 0.7) -> Optional[str]:
        """
        统一的聊天完成接口
        
        :param messages: 消息列表，格式为 [{"role": "system", "content": "..."}]
        :param temperature: 温度参数，控制输出随机性
        :return: AI 生成的文本内容
        """
        if not self.api_key and self.provider == "deepseek":
            return None
        
        try:
            if self.provider == "deepseek":
                return await self._call_deepseek(messages, temperature)
            elif self.provider == "ollama":
                return await self._call_ollama(messages, temperature)
            else:
                return None
        except Exception as e:
            print(f"AI 调用失败: {str(e)}")
            return None
    
    async def _call_deepseek(self, messages: List[Dict[str, str]], temperature: float) -> Optional[str]:
        """调用 DeepSeek API"""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        data = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": 2000
        }
        
        # 使用更长的超时时间（10分钟），兼容本地大模型的推理速度
        async with httpx.AsyncClient(timeout=600.0) as client:
            response = await client.post(self.base_url, headers=headers, json=data)
            response.raise_for_status()
            result = response.json()
            return result.get("choices", [{}])[0].get("message", {}).get("content", "")
    
    async def _call_ollama(self, messages: List[Dict[str, str]], temperature: float) -> Optional[str]:
        """调用 Ollama 本地模型 API"""
        headers = {
            "Content-Type": "application/json"
        }
        
        data = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "stream": False
        }
        
        print(f"[Ollama] 调用地址: {self.base_url}")
        print(f"[Ollama] 使用模型: {self.model}")
        
        async with httpx.AsyncClient(timeout=1200.0) as client:
            try:
                response = await client.post(self.base_url, headers=headers, json=data)
                print(f"[Ollama] 响应状态码: {response.status_code}")
                response.raise_for_status()
                result = response.json()
                content = result.get("message", {}).get("content", "")
                print(f"[Ollama] 响应内容长度: {len(content)}")
                
                content = self._clean_ollama_response(content)
                return content
            except httpx.ConnectError as e:
                print(f"[Ollama] 连接失败: {str(e)}")
                print(f"[Ollama] 请检查 Ollama 服务是否启动，地址是否正确: {self.base_url}")
                return None
            except httpx.HTTPStatusError as e:
                print(f"[Ollama] HTTP 错误: {e.response.status_code} - {e.response.text}")
                return None
            except Exception as e:
                print(f"[Ollama] 调用异常: {type(e).__name__}: {str(e)}")
                return None
    
    async def test_connection(self) -> Dict[str, Any]:
        """
        测试连接是否正常
        
        :return: 测试结果，包含 status 和 message
        """
        test_messages = [
            {"role": "system", "content": "你是一个测试助手，请直接回复 'OK'"},
            {"role": "user", "content": "请回复 OK"}
        ]
        
        try:
            result = await self.chat_completion(test_messages, temperature=0.0)
            if result and "OK" in result:
                return {"status": "success", "message": "连接成功"}
            else:
                return {"status": "error", "message": f"连接异常，返回: {result}"}
        except Exception as e:
            return {"status": "error", "message": str(e)}


def build_analyze_prompt(stats: Dict[str, Any]) -> List[Dict[str, str]]:
    """
    构建打字分析提示词
    
    :param stats: 打字统计数据
    :return: 格式化的 messages 列表
    """
    system_prompt = """你是专业打字教练，请分析用户数据并返回JSON报告。
    
必须返回纯JSON格式，包含字段：
- summary: 总体评价（30字内）
- strengths: 优势列表（数组）
- weaknesses: 待改进列表（数组）
- suggestions: 改进建议（数组，至少3条）"""
    
    error_chars_str = ",".join([e.get("char", "") for e in stats.get("error_chars", [])][:5])
    
    user_prompt = f"""分析数据：速度{stats.get('wpm', 0)}WPM，准确率{stats.get('accuracy', 0)}%，用时{stats.get('duration', 0)}秒，错误{stats.get('error_count', 0)}次。
常见错误字符：{error_chars_str}
语言：{stats.get('test_type', 'cn')}

返回JSON格式。"""
    
    return [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ]


def build_exercise_prompt(mistakes: List[str], test_type: str, word_count: int) -> List[Dict[str, str]]:
    """
    构建针对性练习生成提示词
    
    :param mistakes: 错误字符/词列表
    :param test_type: 测试类型（cn/en）
    :param word_count: 生成字数
    :return: 格式化的 messages 列表
    """
    mistakes_str = "、".join(mistakes)
    lang_text = "中文" if test_type == "cn" else "英文"
    
    system_prompt = """你是一位专业的打字练习素材生成器。
    
请根据用户的错误字符列表，生成一篇针对性练习文章。要求：
1. 文章中密集包含这些错误字符/词（每个至少出现2次）
2. 主题自然流畅，适合打字练习
3. 难度适中
4. 返回纯文本，不要包含其他格式或解释"""
    
    user_prompt = f"""用户经常打错以下{lang_text}字符/词：{mistakes_str}

请生成一篇{word_count}字左右的{lang_text}练习文章，要求包含上述错误字符。返回纯文本即可。"""
    
    return [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ]


async def call_deepseek_api(prompt: str, max_tokens: int = 500) -> Optional[str]:
    """兼容旧的 API 调用方式"""
    client = AIClient()
    messages = [{"role": "user", "content": prompt}]
    return await client.chat_completion(messages)


async def generate_text(text_type: str, word_count: int, difficulty: str, 
                       include_punctuation: bool, include_case: bool, 
                       domain: Optional[str] = None, custom_prompt: Optional[str] = None) -> str:
    if custom_prompt:
        prompt = custom_prompt
    else:
        domain_text = f"，专业领域：{domain}" if domain else ""
        punctuation_text = "包含标点" if include_punctuation else "不含标点"
        case_text = "包含大小写" if include_case else "全小写"
        
        prompt = f"""生成一段{word_count}字左右的{text_type}文本，难度{difficulty}，{punctuation_text}，{case_text}{domain_text}，适合打字练习。"""
    
    result = await call_deepseek_api(prompt, max_tokens=word_count * 2)
    return result or "未能生成文本，请重试。"


async def generate_mistake_exercise(wrong_words: List[str], length: int = 150) -> str:
    wrong_list_str = "、".join(wrong_words)
    prompt = f"""你是一个专业的打字练习素材生成器。用户经常打错以下字符：{wrong_list_str}。
请生成一篇{length}字左右的短文，要求密集包含这些字符（每个至少出现2次），主题自选，难度中等，段落清晰。"""
    
    result = await call_deepseek_api(prompt, max_tokens=length * 2)
    return result or "未能生成练习文本，请重试。"


async def rate_difficulty(content: str) -> Dict[str, Any]:
    prompt = f"""分析以下文本的打字难度：
{content}

请评估难度等级（入门/进阶/大师），并给出评分（0-10分），同时提供分析数据：
- 生僻字占比
- 最长句子长度
- 平均词长
- 标点密度

输出格式：难度等级|评分|生僻字占比|最长句子长度|平均词长|标点密度"""
    
    result = await call_deepseek_api(prompt, max_tokens=200)
    if not result:
        return {"difficulty": "medium", "score": 5.0, "analysis": {}}
    
    parts = result.split("|")
    if len(parts) >= 6:
        return {
            "difficulty": parts[0].strip(),
            "score": float(parts[1].strip()),
            "analysis": {
                "rare_char_ratio": float(parts[2].strip()),
                "max_sentence_length": int(parts[3].strip()),
                "avg_word_length": float(parts[4].strip()),
                "punctuation_density": float(parts[5].strip())
            }
        }
    
    return {"difficulty": "medium", "score": 5.0, "analysis": {}}


async def get_hint(word: str) -> Dict[str, str]:
    prompt = f"""请为以下文字提供打字练习提示：{word}

如果是中文，请提供：
- 拼音
- 形近字
- 记忆方法

如果是英文，请提供：
- 音标
- 词根词缀
- 记忆技巧

输出简洁明了。"""
    
    result = await call_deepseek_api(prompt, max_tokens=150)
    if not result:
        return {"word": word, "hint": "暂无提示", "type": "unknown"}
    
    return {"word": word, "hint": result.strip(), "type": "chinese" if '\u4e00' <= word <= '\u9fff' else "english"}


async def generate_diagnosis(score_id: int, user_id: int, wpm: int, accuracy: float, 
                            error_chars: List[Dict[str, int]]) -> Dict[str, Any]:
    error_str = ", ".join([f"{e['char']}({e['count']}次)" for e in error_chars[:10]])
    
    prompt = f"""作为打字练习教练，分析以下打字成绩并生成诊断报告：
用户ID: {user_id}
速度: {wpm} WPM
正确率: {accuracy}%
错误字符: {error_str}

请提供：
1. 高频易错字TOP10分析
2. 指法短板（偏旁、符号、数字）
3. 综合评级（入门/熟练/专业/速录师）
4. 定制训练建议"""
    
    result = await call_deepseek_api(prompt, max_tokens=500)
    
    rating = "入门"
    if wpm >= 80 and accuracy >= 95:
        rating = "速录师"
    elif wpm >= 60 and accuracy >= 90:
        rating = "专业"
    elif wpm >= 40 and accuracy >= 80:
        rating = "熟练"
    
    return {
        "score_id": score_id,
        "user_id": user_id,
        "top_mistakes": error_chars[:10],
        "finger_weakness": ["数字", "标点", "特殊符号"],
        "rhythm_analysis": {"avg_interval": 150, "pause_count": 5},
        "rating": rating,
        "training_plan": result or "建议多练习，提高准确率。"
    }


async def compare_users(user_id: int) -> Dict[str, Any]:
    prompt = f"""分析用户{user_id}的打字水平与全网用户对比：

请给出：
1. 速度排名百分比
2. 准确率排名百分比
3. 综合排名百分比
4. 与程序员/学生/文员等职业的对比
5. 改进建议"""
    
    result = await call_deepseek_api(prompt, max_tokens=300)
    
    return {
        "user_id": user_id,
        "comparison": {"wpm": 65, "accuracy": 88},
        "percentile": {"wpm": 75, "accuracy": 82, "overall": 78},
        "insights": result.split("\n") if result else ["继续努力！"]
    }


async def rewrite_text(text: str, style: str) -> str:
    style_map = {
        "funny": "搞笑幽默风格",
        "literary": "文艺优雅风格",
        "passionate": "热血激昂风格",
        "professional": "专业正式风格"
    }
    
    prompt = f"""将以下文本改写成{style_map.get(style, style)}：
{text}"""
    
    result = await call_deepseek_api(prompt, max_tokens=500)
    return result or text
