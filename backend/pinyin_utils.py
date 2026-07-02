from pypinyin import lazy_pinyin, Style, pinyin
import json
import os
from typing import Dict, List, Tuple

# 常用汉字表（用于构建音节-汉字映射）
COMMON_CHARS = """
一二三四五六七八九十百千万亿
人大小中上下左右前后东西南北
天地日月星云山水火木土金木
花草树鸟鱼虫马牛羊狗猫猪鸡鸭
爸妈兄弟姐妹儿女爷奶叔姑姨
你我他她它们自己谁什么哪
好坏美丑香臭甜苦酸辣咸淡
远近高低长短快慢新旧老幼
冷热饿饱笑哭爱恨喜怒哀乐
走跑跳飞游吃喝看听说读写
学教书纸笔本尺包本册页
米面饭茶菜鱼肉蛋酒奶糖
车船门窗户床桌椅柜灯伞
衣鞋帽裙裤袜巾帕钟表镜
春夏秋冬年月日时分秒
红黄蓝绿紫黑白灰金银
国家城市乡村街道学校
教师医生工农商军警法
工农兵学科数理化文史
语文数学英语物理化学
音乐美术体育劳动信息
思想品德法治安全健康
东南西北中前后左右上下
春秋冬夏冷暖热凉阴晴雨雪
日月星辰江河湖海山峰岭谷
花草树林梅兰竹菊松柏杨柳
鸟兽虫鱼龙凤狮虎象鹿熊猫
米面粮油酒醋茶糖酱菜瓜豆
锅碗瓢盆桌椅板凳床铺枕被
衣裤鞋帽巾帕伞扇钟表镜梳
刀剪笔墨纸砚琴棋书画印
车船飞机枪炮刀剑弓箭
喜怒哀乐爱恶欲惊惧忧愁
眼耳口鼻舌牙喉手足头脸
心肝脾肺肾肠胃胆骨血皮
春夏秋冬风花雪月山水
梅兰竹菊琴棋书画
""".strip().replace('\n', '').replace(' ', '')

# 预生成音节-汉字映射表（全局缓存）
_syllable_map_cache: Dict[str, List[str]] = None


def build_syllable_map() -> Dict[str, List[str]]:
    """
    构建音节到同音字的映射表
    返回: {音节: [同音字列表]}
    """
    global _syllable_map_cache
    if _syllable_map_cache is not None:
        return _syllable_map_cache
    
    syllable_map: Dict[str, List[str]] = {}
    
    for char in COMMON_CHARS:
        # 获取无调拼音
        py_list = lazy_pinyin(char, style=Style.NORMAL)
        if py_list and py_list[0]:
            syllable = py_list[0]
            if syllable not in syllable_map:
                syllable_map[syllable] = []
            if char not in syllable_map[syllable]:
                syllable_map[syllable].append(char)
    
    _syllable_map_cache = syllable_map
    return syllable_map


def text_to_exercise(text: str) -> Dict:
    """
    将文本转换为练习题格式
    参数:
        text: 中文文本
    返回:
        {
            "prompt_pinyin": [...],  # 拼音数组（无调）
            "answer_hanzi": [...],  # 汉字数组
        }
    """
    # 过滤掉非汉字字符（保留标点符号作为分隔）
    hanzi_list = []
    pinyin_list = []
    
    for char in text:
        # 判断是否为汉字（基本汉字区）
        if '\u4e00' <= char <= '\u9fff':
            hanzi_list.append(char)
            py = lazy_pinyin(char, style=Style.NORMAL)
            pinyin_list.append(py[0] if py else '')
        elif char in '，。！？、；：""''（）《》【】':
            # 标点符号单独处理
            hanzi_list.append(char)
            pinyin_list.append('')
    
    return {
        "prompt_pinyin": pinyin_list,
        "answer_hanzi": hanzi_list
    }


def is_valid_char_for_syllable(char: str, syllable: str) -> bool:
    """
    校验汉字是否属于指定音节的同音字
    参数:
        char: 汉字
        syllable: 音节（无调拼音）
    返回:
        bool: 是否合法
    """
    syllable_map = build_syllable_map()
    if syllable not in syllable_map:
        # 如果不在映射表中，直接检查拼音
        py_list = lazy_pinyin(char, style=Style.NORMAL)
        return py_list[0] == syllable if py_list else False
    return char in syllable_map[syllable]


def get_valid_chars(syllable: str) -> List[str]:
    """
    获取某音节的所有合法同音字
    参数:
        syllable: 音节（无调拼音）
    返回:
        同音字列表
    """
    syllable_map = build_syllable_map()
    return syllable_map.get(syllable, [])


def load_exercises() -> Dict:
    """
    加载内置题库
    """
    exercises_path = os.path.join(os.path.dirname(__file__), 'exercises.json')
    with open(exercises_path, 'r', encoding='utf-8') as f:
        return json.load(f)
