from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List, Dict, Any

class AIConfig(BaseModel):
    model_config = ConfigDict(extra='ignore')
    
    provider: str = "deepseek"
    api_key: Optional[str] = None
    base_url: Optional[str] = None
    model: Optional[str] = None

class AnalyzeTypingRequest(BaseModel):
    model_config = ConfigDict(extra='ignore')
    
    accuracy: float
    wpm: int
    duration: int
    total_chars: int
    correct_chars: int
    error_count: int
    error_chars: List[Dict[str, Any]]
    test_type: str = "cn"
    ai_config: Optional[AIConfig] = None
    article_id: Optional[int] = None
    practice_type: Optional[str] = None

class AnalyzeTypingResponse(BaseModel):
    summary: str
    strengths: List[str]
    weaknesses: List[str]
    suggestions: List[str]
    detailed_report: Optional[str] = None

class GenerateExerciseFromMistakesRequest(BaseModel):
    model_config = ConfigDict(extra='ignore')
    
    mistakes: List[str]
    test_type: str = "cn"
    word_count: int = 150
    ai_config: Optional[AIConfig] = None
    practice_type: Optional[str] = "general"

class GenerateExerciseFromMistakesResponse(BaseModel):
    generated_text: str

class TestConnectionRequest(BaseModel):
    ai_config: AIConfig

class TestConnectionResponse(BaseModel):
    status: str
    message: str

class AIGenerateTextRequest(BaseModel):
    text_type: str = "general"
    word_count: int = 100
    difficulty: str = "medium"
    include_punctuation: bool = True
    include_case: bool = True
    domain: Optional[str] = None
    custom_prompt: Optional[str] = None

class AIGenerateTextResponse(BaseModel):
    text: str
    prompt_used: str

class AIGenerateMistakeExerciseRequest(BaseModel):
    wrong_words: List[str]
    length: int = 150

class AIGenerateMistakeExerciseResponse(BaseModel):
    text: str

class AIRateDifficultyRequest(BaseModel):
    content: str

class AIRateDifficultyResponse(BaseModel):
    difficulty: str
    score: float
    analysis: Dict[str, float]

class AIHintRequest(BaseModel):
    word: str

class AIHintResponse(BaseModel):
    word: str
    hint: str
    type: str

class AIDiagnosisRequest(BaseModel):
    score_id: int

class AIDiagnosisResponse(BaseModel):
    score_id: int
    user_id: int
    top_mistakes: List[Dict[str, int]]
    finger_weakness: List[str]
    rhythm_analysis: Dict[str, float]
    rating: str
    training_plan: str

class AICompareRequest(BaseModel):
    user_id: int
    compare_with: Optional[int] = None

class AICompareResponse(BaseModel):
    user_id: int
    comparison: Dict[str, float]
    percentile: Dict[str, int]
    insights: List[str]

class AIRewriteRequest(BaseModel):
    text: str
    style: str = "funny"

class AIRewriteResponse(BaseModel):
    original_text: str
    rewritten_text: str
    style: str

class AITTSRequest(BaseModel):
    text: str
    rate: float = 1.0

class AITTSResponse(BaseModel):
    audio_url: Optional[str] = None
    audio_base64: Optional[str] = None

# ===== 仪表盘相关 schemas =====

class RadarData(BaseModel):
    """雷达图五维能力数据"""
    speed: float = 0.0       # 速度（百分制）
    accuracy: float = 0.0    # 准确率（百分制）
    stability: float = 0.0   # 稳定性（百分制）
    technique: float = 0.0   # 指法技巧（百分制）
    endurance: float = 0.0  # 耐力（百分制）

class DashboardResponse(BaseModel):
    """仪表盘聚合数据"""
    level: int = 1
    level_name: str = "入门"
    total_duration: int = 0  # 总练习时长（分钟）
    avg_wpm: int = 0
    avg_accuracy: float = 0.0
    total_practices: int = 0
    radar: RadarData
    latest_trend: List[int] = []  # 近期 WPM 趋势
    diagnosis: str = ""
    recommended_action: str = ""
    top_strengths: List[str] = []
    top_weaknesses: List[str] = []

class DailyChallengeResponse(BaseModel):
    """每日挑战响应"""
    article_id: int
    title: str
    content: str
    challenge_date: str
    already_completed: bool = False

class WordCloudItem(BaseModel):
    """词云数据项"""
    name: str  # 错误字符
    value: int  # 出现次数

class MistakeWordcloudResponse(BaseModel):
    """错误词云响应"""
    data: List[WordCloudItem]

class ProgressPoint(BaseModel):
    """对手进度点"""
    time: float  # 时间（秒）
    wpm: float   # 该时刻的 WPM

class MockOpponentRequest(BaseModel):
    """模拟对手请求"""
    difficulty: str = "normal"  # bronze/silver/gold/normal

class MockOpponentResponse(BaseModel):
    """模拟对手响应"""
    opponent_name: str
    opponent_avatar: str = ""
    duration: int = 60  # 总用时（秒）
    progress: List[ProgressPoint]

class LearningStageArticle(BaseModel):
    """学习路径阶段文章"""
    id: int
    title: str

class LearningStage(BaseModel):
    """学习路径阶段"""
    id: int
    title: str
    description: str
    article_count: int
    articles: List[LearningStageArticle]

class LearningPathResponse(BaseModel):
    """学习路径响应"""
    stages: List[LearningStage]
    total_articles: int = 0