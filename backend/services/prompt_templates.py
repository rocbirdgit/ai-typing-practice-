"""
提示词模板库
根据文章类型提供定制化的AI分析和练习生成提示词

设计原则：
1. 明确角色：系统提示词设定为专业打字教练
2. 数据驱动：将数值转换为自然语言描述
3. 输出约束：强制要求返回合法JSON
4. 类型差异化：针对不同练习类型提供专项分析指令
"""

from typing import List, Dict, Any


PRACTICE_TYPES = [
    "general",
    "pinyin",
    "punctuation",
    "long_sentence",
    "english_tech"
]


def build_analysis_prompt(stats: Dict[str, Any], practice_type: str) -> List[Dict[str, str]]:
    """
    根据文章类型构建打字分析提示词
    
    :param stats: 打字统计数据
    :param practice_type: 练习类型
    :return: 格式化的messages列表（system + user）
    """
    system_prompt = _get_analysis_system_prompt(practice_type)
    user_prompt = _build_analysis_user_prompt(stats, practice_type)
    
    return [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ]


def build_exercise_prompt(mistakes: List[str], practice_type: str, 
                          test_type: str, word_count: int) -> List[Dict[str, str]]:
    """
    根据文章类型构建练习生成提示词
    
    :param mistakes: 错误字符列表
    :param practice_type: 练习类型
    :param test_type: 测试类型（cn/en）
    :param word_count: 生成字数
    :return: 格式化的messages列表（system + user）
    """
    system_prompt = _get_exercise_system_prompt(practice_type)
    user_prompt = _build_exercise_user_prompt(mistakes, practice_type, test_type, word_count)
    
    return [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ]


def _get_analysis_system_prompt(practice_type: str) -> str:
    """
    获取指定类型的系统提示词
    
    :param practice_type: 练习类型
    :return: 系统提示词文本
    """
    base_prompt = """你是一位专业的打字练习教练，精通各种打字技巧和练习方法。

你的任务是根据用户的打字数据进行深入分析，并提供专业的改进建议。

必须严格返回纯JSON格式，包含以下字段：
- summary: 总体评价（30字以内）
- strengths: 优势列表（数组，每个条目不超过20字）
- weaknesses: 待改进列表（数组，每个条目不超过20字）
- suggestions: 改进建议（数组，至少3条，每条不超过50字）
- detailed_report: 详细分析报告（可选，200字以内）

JSON示例：
{"summary":"总体表现良好","strengths":["速度稳定","准确率高"],"weaknesses":["标点易错"],"suggestions":["多练习标点输入"],"detailed_report":""}

请确保返回的JSON格式正确，不要包含其他任何文本。"""

    type_specific = {
        "general": """
分析重点：
- 综合评估速度与准确率的平衡
- 识别常见错误模式
- 评估整体表现是否符合练习目标""",
        
        "pinyin": """
分析重点（拼音练习）：
- 重点关注声母、韵母、声调的错误分布
- 识别平翘舌、前后鼻音、n/l等易错音
- 评估拼音输入的整体准确性
- 判断是否存在习惯性错误音节""",
        
        "punctuation": """
分析重点（标点练习）：
- 重点分析标点符号的正确率
- 识别易混淆的标点（如全角/半角、中英文标点混用）
- 评估标点与文字的搭配习惯
- 判断是否存在遗漏标点的情况""",
        
        "long_sentence": """
分析重点（长句练习）：
- 评估长句输入的耐力和稳定性
- 分析速度衰减情况（前半段vs后半段）
- 识别长句中的错误集中区域
- 判断换行和段落处理能力""",
        
        "english_tech": """
分析重点（英文技术术语练习）：
- 重点关注专业术语的拼写正确率
- 分析大小写转换的准确性
- 评估单词间距和格式规范
- 判断是否存在常见的打字错误（如字母顺序颠倒）"""
    }

    return base_prompt + (type_specific.get(practice_type, type_specific["general"]))


def _build_analysis_user_prompt(stats: Dict[str, Any], practice_type: str) -> str:
    """
    构建用户数据描述提示词
    
    :param stats: 打字统计数据
    :param practice_type: 练习类型
    :return: 用户提示词文本
    """
    error_chars = stats.get("error_chars", [])
    error_chars_str = ",".join([e.get("char", "") for e in error_chars[:5]])
    
    type_labels = {
        "general": "通用打字",
        "pinyin": "拼音输入",
        "punctuation": "标点符号",
        "long_sentence": "长句输入",
        "english_tech": "英文技术术语"
    }
    
    user_prompt = f"""请分析以下{type_labels.get(practice_type, '通用打字')}练习数据：

基本数据：
- 打字速度：{stats.get('wpm', 0)} WPM（字/分钟）
- 准确率：{stats.get('accuracy', 0)}%
- 用时：{stats.get('duration', 0)}秒
- 总字符数：{stats.get('total_chars', 0)}
- 正确字符：{stats.get('correct_chars', 0)}
- 错误次数：{stats.get('error_count', 0)}

常见错误字符：{error_chars_str if error_chars_str else '无'}

请针对{type_labels.get(practice_type, '通用打字')}类型的特点进行专项分析。

返回JSON格式。"""
    
    return user_prompt


def _get_exercise_system_prompt(practice_type: str) -> str:
    """
    获取练习生成的系统提示词
    
    :param practice_type: 练习类型
    :return: 系统提示词文本
    """
    base_prompt = """你是一位专业的打字练习素材生成器。

请根据用户的错误字符列表和指定的练习类型，生成一篇针对性练习文章。

要求：
1. 文章中必须密集包含这些错误字符/词（每个至少出现2次）
2. 主题自然流畅，适合打字练习
3. 难度适中，符合指定的练习类型特点
4. 返回纯文本，不要包含其他格式或解释
5. 长度控制在指定字数左右"""

    type_specific = {
        "general": """
文章特点（通用类型）：
- 内容多样化，包含日常词汇和常见句型
- 难度均衡，适合综合练习""",
        
        "pinyin": """
文章特点（拼音类型）：
- 大量包含易错音节（如平翘舌、前后鼻音、n/l等）
- 词语选择注重声母韵母的多样性
- 适合拼音输入法练习""",
        
        "punctuation": """
文章特点（标点类型）：
- 包含丰富多样的标点符号（逗号、句号、顿号、分号、引号等）
- 句子结构多样，需要正确使用各种标点
- 注重标点与文字的搭配练习""",
        
        "long_sentence": """
文章特点（长句类型）：
- 包含多个长句子（20字以上）
- 段落结构清晰，练习换行和段落处理
- 注重长句输入的耐力训练""",
        
        "english_tech": """
文章特点（英文技术术语类型）：
- 包含常见的英文技术术语和专业词汇
- 注意大小写规范
- 包含适当的技术相关内容
- 注重专业术语的拼写准确性"""
    }

    return base_prompt + (type_specific.get(practice_type, type_specific["general"]))


def _build_exercise_user_prompt(mistakes: List[str], practice_type: str, 
                                test_type: str, word_count: int) -> str:
    """
    构建练习生成的用户提示词
    
    :param mistakes: 错误字符列表
    :param practice_type: 练习类型
    :param test_type: 测试类型（cn/en）
    :param word_count: 生成字数
    :return: 用户提示词文本
    """
    lang_text = "中文" if test_type == "cn" else "英文"
    mistakes_str = "、".join(mistakes)
    
    type_labels = {
        "general": "通用",
        "pinyin": "拼音",
        "punctuation": "标点",
        "long_sentence": "长句",
        "english_tech": "英文技术"
    }
    
    user_prompt = f"""用户经常打错以下{lang_text}字符/词：{mistakes_str}

请生成一篇约{word_count}字的{type_labels.get(practice_type, '通用')}类型{lang_text}练习文章。

要求：
1. 必须包含上述错误字符/词（每个至少出现2次）
2. 符合{type_labels.get(practice_type, '通用')}练习类型的特点
3. 主题自然流畅，适合打字练习
4. 返回纯文本即可，不要包含标题或解释"""
    
    return user_prompt
