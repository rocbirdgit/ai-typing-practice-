from fastapi import APIRouter, Depends, Query, HTTPException, Header, Response
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc
from sqlalchemy.orm import selectinload
from core.database import get_db
from services.ai_client import (
    AIClient,
    generate_text,
    generate_mistake_exercise,
    rate_difficulty,
    get_hint,
    generate_diagnosis,
    compare_users,
    rewrite_text
)
from services.prompt_templates import build_analysis_prompt, build_exercise_prompt
from services.article_service import get_article_by_id
import json
import math
import random
from datetime import date, timedelta
from typing import Optional, List
from services.score_service import get_score_by_id
from services.article_service import update_article_difficulty
from services.auth_service import create_guest_user
from models import Score, MistakeFocus, DailyChallenge, Article, User
from schemas.ai import (
    AIConfig,
    AnalyzeTypingRequest,
    AnalyzeTypingResponse,
    GenerateExerciseFromMistakesRequest,
    GenerateExerciseFromMistakesResponse,
    TestConnectionRequest,
    TestConnectionResponse,
    AIGenerateTextRequest,
    AIGenerateTextResponse,
    AIGenerateMistakeExerciseRequest,
    AIGenerateMistakeExerciseResponse,
    AIRateDifficultyRequest,
    AIRateDifficultyResponse,
    AIHintResponse,
    AIDiagnosisRequest,
    AIDiagnosisResponse,
    AICompareRequest,
    AICompareResponse,
    AIRewriteRequest,
    AIRewriteResponse,
    AITTSRequest,
    AITTSResponse,
    DashboardResponse,
    RadarData,
    DailyChallengeResponse,
    MistakeWordcloudResponse,
    WordCloudItem,
    MockOpponentRequest,
    MockOpponentResponse,
    ProgressPoint,
    LearningPathResponse,
    LearningStage,
    LearningStageArticle
)

router = APIRouter(prefix="/ai", tags=["ai"])

@router.post("/generate-text", response_model=AIGenerateTextResponse)
async def generate_text_endpoint(request: AIGenerateTextRequest):
    text = await generate_text(
        request.text_type,
        request.word_count,
        request.difficulty,
        request.include_punctuation,
        request.include_case,
        request.domain,
        request.custom_prompt
    )
    
    return {"text": text, "prompt_used": request.custom_prompt or "auto-generated"}

@router.post("/generate-mistake-exercise", response_model=AIGenerateMistakeExerciseResponse)
async def generate_mistake_exercise_endpoint(request: AIGenerateMistakeExerciseRequest):
    text = await generate_mistake_exercise(request.wrong_words, request.length)
    return {"text": text}

@router.post("/rate-difficulty", response_model=AIRateDifficultyResponse)
async def rate_difficulty_endpoint(request: AIRateDifficultyRequest):
    result = await rate_difficulty(request.content)
    return result

@router.get("/hint", response_model=AIHintResponse)
async def get_hint_endpoint(word: str = Query(...)):
    result = await get_hint(word)
    return result

@router.post("/diagnosis", response_model=AIDiagnosisResponse)
async def diagnosis_endpoint(
    request: AIDiagnosisRequest,
    db: AsyncSession = Depends(get_db)
):
    score = await get_score_by_id(db, request.score_id)
    if not score:
        return {"score_id": request.score_id, "user_id": 0, "top_mistakes": [], 
                "finger_weakness": [], "rhythm_analysis": {}, "rating": "入门", "training_plan": ""}
    
    result = await generate_diagnosis(
        score.id,
        score.user_id,
        score.wpm,
        score.accuracy,
        score.error_chars or []
    )
    return result

@router.post("/compare", response_model=AICompareResponse)
async def compare_endpoint(request: AICompareRequest):
    result = await compare_users(request.user_id)
    return result

@router.post("/rewrite", response_model=AIRewriteResponse)
async def rewrite_endpoint(request: AIRewriteRequest):
    rewritten = await rewrite_text(request.text, request.style)
    return {
        "original_text": request.text,
        "rewritten_text": rewritten,
        "style": request.style
    }

@router.post("/tts", response_model=AITTSResponse)
async def tts_endpoint(request: AITTSRequest):
    return {"audio_url": None, "audio_base64": None}


@router.post("/analyze-typing", response_model=AnalyzeTypingResponse)
async def analyze_typing(request: AnalyzeTypingRequest, db: AsyncSession = Depends(get_db)):
    """
    分析打字测试数据，生成专业分析报告
    
    :param request: 包含打字统计数据、文章ID、练习类型和可选的 AI 配置
    :param db: 数据库会话
    :return: 结构化的分析报告
    """
    try:
        config_dict = request.ai_config.dict() if request.ai_config else None
        client = AIClient(config_dict)
        
        practice_type = request.practice_type
        if not practice_type and request.article_id:
            article = await get_article_by_id(db, request.article_id)
            practice_type = article.practice_type.value if article else 'general'
        if not practice_type:
            practice_type = 'general'
        
        stats = {
            "accuracy": request.accuracy,
            "wpm": request.wpm,
            "duration": request.duration,
            "total_chars": request.total_chars,
            "correct_chars": request.correct_chars,
            "error_count": request.error_count,
            "error_chars": request.error_chars,
            "test_type": request.test_type
        }
        
        messages = build_analysis_prompt(stats, practice_type)
        result = await client.chat_completion(messages)
        
        if not result:
            raise HTTPException(status_code=500, detail="AI 服务不可用")
        
        try:
            report = json.loads(result)
            return AnalyzeTypingResponse(
                summary=report.get("summary", ""),
                strengths=report.get("strengths", []),
                weaknesses=report.get("weaknesses", []),
                suggestions=report.get("suggestions", []),
                detailed_report=report.get("detailed_report")
            )
        except json.JSONDecodeError:
            return AnalyzeTypingResponse(
                summary=result[:200],
                strengths=["AI 分析已完成"],
                weaknesses=[],
                suggestions=["请参考详细报告"],
                detailed_report=result
            )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"分析失败: {str(e)}")


@router.post("/generate-exercise-from-mistakes", response_model=GenerateExerciseFromMistakesResponse)
async def generate_exercise_from_mistakes(request: GenerateExerciseFromMistakesRequest):
    """
    根据错误字符生成针对性练习文章
    
    :param request: 包含错误字符列表、测试类型、练习类型和可选的 AI 配置
    :return: 生成的练习文本
    """
    try:
        config_dict = request.ai_config.dict() if request.ai_config else None
        client = AIClient(config_dict)
        
        practice_type = request.practice_type or 'general'
        
        messages = build_exercise_prompt(
            request.mistakes, 
            practice_type, 
            request.test_type, 
            request.word_count
        )
        result = await client.chat_completion(messages)
        
        if not result:
            raise HTTPException(status_code=500, detail="AI 服务不可用")
        
        return GenerateExerciseFromMistakesResponse(generated_text=result.strip())
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"生成练习失败: {str(e)}")


@router.post("/test-connection", response_model=TestConnectionResponse)
async def test_connection(request: TestConnectionRequest):
    """
    测试 AI 连接是否正常
    
    :param request: 包含 AI 配置
    :return: 测试结果
    """
    try:
        config_dict = request.ai_config.dict()
        client = AIClient(config_dict)
        result = await client.test_connection()
        return TestConnectionResponse(
            status=result["status"],
            message=result["message"]
        )
    except ValueError as e:
        return TestConnectionResponse(status="error", message=str(e))
    except Exception as e:
        return TestConnectionResponse(status="error", message=str(e))


# ===== 仪表盘相关接口 =====

def get_user_id_from_header(x_user_id: Optional[str] = Header(None)) -> Optional[int]:
    """从请求头获取用户 ID"""
    if x_user_id:
        try:
            return int(x_user_id)
        except ValueError:
            return None
    return None


async def get_or_create_user(
    x_user_id: Optional[str] = Header(None),
    db: AsyncSession = Depends(get_db)
) -> int:
    """
    获取或创建用户 ID
    优先从请求头获取，否则创建游客用户
    """
    user_id = get_user_id_from_header(x_user_id)
    if user_id:
        return user_id
    
    guest_user = await create_guest_user(db)
    return guest_user.id

@router.get("/dashboard", response_model=DashboardResponse)
async def get_dashboard(
    response: Response,
    user_id: int = Depends(get_or_create_user),
    db: AsyncSession = Depends(get_db)
):
    """
    获取仪表盘聚合数据，包括五维能力雷达图、等级、诊断等
    """
    response.headers["x-user-id"] = str(user_id)
    
    # 查询用户成绩
    scores_query = select(Score).where(Score.user_id == user_id).order_by(desc(Score.created_at)).limit(100)
    result = await db.execute(scores_query)
    scores = result.scalars().all()
    
    if not scores:
        return DashboardResponse(radar=RadarData())
    
    # 计算统计数据
    total_practices = len(scores)
    total_duration = sum(s.duration for s in scores) // 60  # 转换为分钟
    avg_wpm = int(sum(s.wpm for s in scores) / total_practices)
    avg_accuracy = sum(s.accuracy for s in scores) / total_practices
    
    # 计算雷达图五维能力
    # 1. speed: 与全站平均对比（假设全站平均 60 WPM）
    site_avg_wpm = 60
    speed = min(100, (avg_wpm / site_avg_wpm) * 100)
    
    # 2. accuracy: 直接使用平均准确率
    accuracy = avg_accuracy
    
    # 3. stability: 1 - (WPM标准差/平均WPM)
    if avg_wpm > 0:
        variance = sum((s.wpm - avg_wpm) ** 2 for s in scores) / total_practices
        std_dev = math.sqrt(variance)
        stability = max(0, min(100, (1 - std_dev / avg_wpm) * 100))
    else:
        stability = 0
    
    # 4. technique: 根据错误类型估算（简化版：使用平均准确率代替）
    technique = avg_accuracy * 0.9  # 假设指法与准确率相关
    
    # 5. endurance: 长文本 vs 短文本 WPM 比值
    long_text_scores = [s.wpm for s in scores if s.duration >= 120]  # 2分钟以上
    short_text_scores = [s.wpm for s in scores if s.duration < 120]
    
    if long_text_scores and short_text_scores:
        avg_long = sum(long_text_scores) / len(long_text_scores)
        avg_short = sum(short_text_scores) / len(short_text_scores)
        endurance = min(100, (avg_long / avg_short * 100)) if avg_short > 0 else 50
    else:
        endurance = 70  # 默认值
    
    # 计算等级
    level = 1
    level_name = "入门"
    if total_practices >= 100 and avg_wpm >= 80:
        level = 5
        level_name = "大师"
    elif total_practices >= 50 and avg_wpm >= 60:
        level = 4
        level_name = "精通"
    elif total_practices >= 20 and avg_wpm >= 45:
        level = 3
        level_name = "熟练"
    elif total_practices >= 5 and avg_wpm >= 30:
        level = 2
        level_name = "进阶"
    
    # 近期趋势（最近 10 次的 WPM）
    latest_trend = [s.wpm for s in reversed(scores[:10])]
    
    # 诊断和建议（基于规则生成）
    diagnosis = ""
    recommended_action = ""
    top_strengths = []
    top_weaknesses = []
    
    if avg_accuracy < 85:
        diagnosis = "准确率偏低，需要加强基础练习"
        recommended_action = "建议从简单文章开始，重点练习准确率"
        top_weaknesses.append("准确率需要提高")
    elif avg_wpm < 40:
        diagnosis = "打字速度有待提升"
        recommended_action = "建议每天坚持练习，逐渐增加难度"
        top_weaknesses.append("打字速度需要提升")
    else:
        diagnosis = "整体表现良好，继续保持！"
        recommended_action = "建议挑战更高难度的文章"
        top_strengths.append("准确率较高")
        top_strengths.append("基础扎实")
    
    if len(scores) < 3:
        diagnosis = "练习次数较少，需要坚持练习"
        recommended_action = "建议每天完成至少一次练习"
        top_weaknesses.append("练习不够持续")
    
    return DashboardResponse(
        level=level,
        level_name=level_name,
        total_duration=total_duration,
        avg_wpm=avg_wpm,
        avg_accuracy=round(avg_accuracy, 1),
        total_practices=total_practices,
        radar=RadarData(
            speed=round(speed, 1),
            accuracy=round(accuracy, 1),
            stability=round(stability, 1),
            technique=round(technique, 1),
            endurance=round(endurance, 1)
        ),
        latest_trend=latest_trend,
        diagnosis=diagnosis,
        recommended_action=recommended_action,
        top_strengths=top_strengths,
        top_weaknesses=top_weaknesses
    )


@router.post("/daily-challenge", response_model=DailyChallengeResponse)
async def daily_challenge(
    response: Response,
    user_id: int = Depends(get_or_create_user),
    db: AsyncSession = Depends(get_db)
):
    """
    生成或获取今日挑战文章
    """
    response.headers["x-user-id"] = str(user_id)
    today = date.today()
    
    # 检查今日是否已有挑战
    query = select(DailyChallenge).where(
        DailyChallenge.user_id == user_id,
        DailyChallenge.challenge_date == today
    )
    result = await db.execute(query)
    existing = result.scalar_one_or_none()
    
    if existing:
        # 返回已有挑战
        article = await get_article_by_id(db, existing.article_id)
        if article:
            return DailyChallengeResponse(
                article_id=article.id,
                title=article.title,
                content=article.content,
                challenge_date=str(today),
                already_completed=True
            )
    
    # 生成新挑战文章（简化版：使用模板生成）
    challenge_title = f"每日挑战 {today.strftime('%Y-%m-%d')}"
    challenge_content = f"""打字练习是提高计算机操作技能的重要方式。通过持续的练习，我们可以显著提升输入速度和质量。
    
今天的挑战文章旨在帮助你提升打字准确率和速度。请认真对待每一个字符，无论是字母、数字还是标点符号，都要力求准确输入。

记住，良好的打字习惯包括：
1. 保持正确的坐姿和手位
2. 眼睛始终注视屏幕，不要低头看键盘
3. 使用全部手指进行输入，不要只用一两个手指
4. 保持均匀的节奏，不要时快时慢

完成今天的挑战后，你可以查看详细的成绩分析，了解自己的优势和不足。

祝你练习愉快！"""
    
    # 创建新文章
    new_article = Article(
        title=challenge_title,
        content=challenge_content,
        author_id=user_id,
        lang="cn",
        difficulty="medium",
        ai_generated=True
    )
    db.add(new_article)
    await db.flush()
    
    # 记录挑战
    challenge = DailyChallenge(
        user_id=user_id,
        article_id=new_article.id,
        challenge_date=today
    )
    db.add(challenge)
    await db.commit()
    
    return DailyChallengeResponse(
        article_id=new_article.id,
        title=challenge_title,
        content=challenge_content,
        challenge_date=str(today),
        already_completed=False
    )


@router.get("/mistake-wordcloud", response_model=MistakeWordcloudResponse)
async def get_mistake_wordcloud(
    response: Response,
    user_id: int = Depends(get_or_create_user),
    db: AsyncSession = Depends(get_db)
):
    """
    获取错误词云数据
    """
    response.headers["x-user-id"] = str(user_id)
    
    # 查询用户的错误字符
    query = select(MistakeFocus).where(
        MistakeFocus.user_id == user_id
    ).order_by(desc(MistakeFocus.count)).limit(50)
    
    result = await db.execute(query)
    mistakes = result.scalars().all()
    
    data = [
        WordCloudItem(name=m.wrong_word, value=m.count)
        for m in mistakes
    ]
    
    return MistakeWordcloudResponse(data=data)


@router.post("/mock-opponent", response_model=MockOpponentResponse)
async def mock_opponent(
    response: Response,
    request: MockOpponentRequest,
    user_id: int = Depends(get_or_create_user),
    db: AsyncSession = Depends(get_db)
):
    """
    生成模拟对手进度曲线
    """
    response.headers["x-user-id"] = str(user_id)
    # 获取用户平均 WPM
    base_wpm = 50  # 默认值
    
    query = select(func.avg(Score.wpm)).where(Score.user_id == user_id)
    result = await db.execute(query)
    avg_wpm = result.scalar()
    if avg_wpm:
        base_wpm = avg_wpm
    
    # 根据难度调整
    difficulty_multipliers = {
        "bronze": 0.7,
        "silver": 0.85,
        "gold": 1.0,
        "normal": 0.9 + random.random() * 0.2
    }
    
    multiplier = difficulty_multipliers.get(request.difficulty, 0.9)
    opponent_wpm = base_wpm * multiplier
    
    # 对手名称
    opponent_names = {
        "bronze": ["打字新手", "慢速选手", "初学者"],
        "silver": ["打字达人", "速度选手", "熟练者"],
        "gold": ["打字大师", "极速选手", "顶尖高手"],
        "normal": ["神秘对手", "随机选手", "挑战者"]
    }
    
    opponent_name = random.choice(opponent_names.get(request.difficulty, opponent_names["normal"]))
    
    # 生成进度曲线（60秒，使用正弦波动模拟真实节奏）
    duration = 60
    progress = []
    
    for t in range(duration):
        # 使用正弦函数模拟波动：基础速度 + 波动
        wave = math.sin(t * 0.15) * 5  # 小幅波动
        noise = random.uniform(-3, 3)  # 随机噪音
        current_wpm = max(10, opponent_wpm + wave + noise)
        progress.append(ProgressPoint(time=float(t), wpm=round(current_wpm, 1)))
    
    return MockOpponentResponse(
        opponent_name=opponent_name,
        opponent_avatar="",
        duration=duration,
        progress=progress
    )


@router.get("/learning-path", response_model=LearningPathResponse)
async def get_learning_path(
    response: Response,
    user_id: int = Depends(get_or_create_user),
    db: AsyncSession = Depends(get_db)
):
    """
    获取个性化学习路径
    """
    response.headers["x-user-id"] = str(user_id)
    
    # 查询用户的错误类型
    stages = []
    
    query = select(MistakeFocus).where(
        MistakeFocus.user_id == user_id
    ).order_by(desc(MistakeFocus.count)).limit(20)
    result = await db.execute(query)
    mistakes = result.scalars().all()
    
    # 根据错误类型分组
    error_categories = {
        "基础字符": [],
        "常用词汇": [],
        "标点符号": [],
        "数字与英文": [],
        "进阶技巧": []
    }
    
    for m in mistakes:
        char = m.wrong_word
        if char in "，。、！？；：""''":
            error_categories["标点符号"].append(m)
        elif char.isdigit():
            error_categories["数字与英文"].append(m)
        elif char.isalpha() and ord(char) < 128:
            error_categories["数字与英文"].append(m)
        elif len(char) == 1:
            error_categories["基础字符"].append(m)
        else:
            error_categories["常用词汇"].append(m)
    
    # 构建阶段
    stage_id = 1
    for category, errors in error_categories.items():
        if errors:
            stage = LearningStage(
                id=stage_id,
                title=f"攻克{category}",
                description=f"针对 {len(errors)} 个 {category} 进行专项练习",
                article_count=len(errors),
                articles=[
                    LearningStageArticle(
                        id=e.id if hasattr(e, 'id') else stage_id * 100 + i,
                        title=f"练习: {e.wrong_word}"
                    )
                    for i, e in enumerate(errors[:5])
                ]
            )
            stages.append(stage)
            stage_id += 1
    
    # 如果没有数据，添加默认阶段
    if not stages:
        stages = [
            LearningStage(
                id=1,
                title="基础练习",
                description="从基础字符开始，循序渐进",
                article_count=3,
                articles=[
                    LearningStageArticle(id=1, title="简单字符练习"),
                    LearningStageArticle(id=2, title="常用汉字练习"),
                    LearningStageArticle(id=3, title="短句练习")
                ]
            ),
            LearningStage(
                id=2,
                title="速度提升",
                description="提升打字速度，保持准确率",
                article_count=3,
                articles=[
                    LearningStageArticle(id=4, title="中等难度文章"),
                    LearningStageArticle(id=5, title="长句练习"),
                    LearningStageArticle(id=6, title="段落练习")
                ]
            )
        ]
    
    return LearningPathResponse(
        stages=stages,
        total_articles=sum(s.article_count for s in stages)
    )
