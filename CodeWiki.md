# KukuType - Code Wiki 文档

## 目录

1. [项目概述](#1-项目概述)
2. [整体架构](#2-整体架构)
3. [后端架构](#3-后端架构)
4. [前端架构](#4-前端架构)
5. [数据库设计](#5-数据库设计)
6. [核心功能模块](#6-核心功能模块)
7. [AI 功能模块](#7-ai-功能模块)
8. [API 接口文档](#8-api-接口文档)
9. [部署与运维](#9-部署与运维)
10. [开发规范](#10-开发规范)
11. [关键文件索引](#11-关键文件索引)

---

## 1. 项目概述

### 1.1 项目名称
**KukuType**

### 1.2 项目简介
一个功能完善的在线打字练习与竞赛平台，支持中英文打字练习、拼音输入练习、多人实时竞赛、AI智能分析等核心功能。采用前后端分离架构，基于 RESTful API 进行数据交互，支持 WebSocket 实时通信。

### 1.3 核心特性
- 多模式打字练习（中英文、拼音、听声打字）
- 实时多人打字竞赛（WebSocket 实时通信）
- AI 智能打字分析与个性化练习生成
- 排行榜系统（今日/本周排名）
- 文章库管理（支持自定义文章）
- 成绩统计与错误分析
- 游客模式（无需登录即可使用）
- **零配置部署**：基于 SQLite 文件型数据库，开源开箱即用，无需安装 MySQL 服务
- 每日挑战（Daily Challenge）激励持续练习

### 1.4 技术栈总览

| 层级 | 技术选型 |
|------|---------|
| 前端框架 | Vue 3.4 + Vite 5.1 |
| 状态管理 | Pinia 2.1 |
| UI 组件库 | Element Plus 2.14 |
| 路由 | Vue Router 4.3 |
| HTTP 客户端 | Axios 1.6 |
| 图表库 | ECharts 5.5 |
| 后端框架 | FastAPI 0.104+ |
| 异步服务器 | Uvicorn 0.24+ |
| ORM | SQLAlchemy 2.0（异步模式） |
| 数据库迁移 | Alembic 1.12+ |
| 数据库 | SQLite 3（零配置，文件型） |
| 数据库驱动 | aiosqlite 0.19+（异步） |
| 缓存/消息 | Redis 7.0（可选） |
| AI Provider | DeepSeek / Ollama |
| 汉字转拼音 | pypinyin 0.49+ |
| 文本转语音 | edge-tts 6.1.8 |
| 部署 | Docker + Docker Compose + Nginx / 本地零配置启动 |

---

## 2. 整体架构

### 2.1 系统架构图

```
┌─────────────────────────────────────────────────────────────┐
│                        Nginx (80)                           │
│  ┌──────────────┐          ┌─────────────────────────────┐  │
│  │  静态资源    │          │  API 代理 / WebSocket 代理  │  │
│  └──────────────┘          └─────────────────────────────┘  │
└────────────────────────┬────────────────────────────────────┘
                         │
          ┌──────────────┴──────────────┐
          │                             │
┌─────────▼─────────┐       ┌───────────▼──────────┐
│   Frontend (5173) │       │   Backend (8000)     │
│   Vue 3 + Vite    │       │   FastAPI + Uvicorn  │
└───────────────────┘       └───────────┬──────────┘
                                        │
                              ┌─────────┴─────────┐
                              │                   │
                      ┌───────▼───────┐   ┌───────▼──────┐
                      │  SQLite 文件  │   │  Redis (可选)│
                      │ data/         │   │  缓存/会话   │
                      │ kukutype.db   │   └──────────────┘
                      └───────────────┘
```

> 说明：SQLite 以文件形式嵌入后端进程，无需独立数据库服务，便于开源项目零配置部署。Redis 为可选项，未配置时不影响核心功能。

### 2.2 设计原则

1. **前后端分离**：前端负责展示与交互，后端负责业务逻辑与数据存储
2. **RESTful API**：统一的 API 设计风格，便于维护与扩展
3. **异步优先**：后端全面采用异步 I/O，提升并发性能
4. **可插拔 AI**：支持多种 AI Provider（DeepSeek / Ollama），配置化切换
5. **游客模式**：降低使用门槛，无需登录即可体验核心功能
6. **零配置部署**：SQLite 文件型数据库，开源项目开箱即用，无需安装数据库服务
7. **容器化部署**：Docker Compose 一键部署，环境一致性（可选）

### 2.3 目录结构

```
DZ/
├── backend/                 # 后端服务（FastAPI）
│   ├── .libs/               # 项目内依赖（沙箱环境下本地安装的库，如 aiosqlite/PIL）
│   ├── alembic/             # 数据库迁移
│   │   └── versions/        # 迁移版本文件
│   ├── audio/               # 音频文件存储
│   ├── core/                # 核心配置模块
│   ├── models/              # SQLAlchemy 数据模型
│   ├── routers/             # API 路由
│   ├── schemas/             # Pydantic 数据模式
│   ├── scripts/             # 运维与初始化脚本
│   │   └── init_db.py       # 数据库初始化脚本（建表 + 种子数据）
│   ├── services/            # 业务逻辑服务
│   ├── main.py              # 应用入口
│   ├── pinyin_utils.py      # 拼音工具函数
│   ├── exercises.json       # 拼音练习数据
│   ├── materials.json       # 听声打字素材
│   ├── seed_data.sql        # SQLite 种子数据 SQL
│   └── requirements.txt     # Python 依赖
├── data/                    # 运行时数据（自动创建）
│   └── kukutype.db          # SQLite 数据库文件
├── frontend/                # 前端应用（Vue 3）
│   ├── public/
│   │   └── cover/           # 视频封面预览页
│   ├── src/
│   │   ├── api/             # API 接口层
│   │   ├── components/      # 公共组件
│   │   ├── composables/     # Vue 组合式函数
│   │   │   ├── keyboard/    # 键盘/计时相关
│   │   │   ├── storage/     # 本地存储
│   │   │   └── websocket/   # WebSocket 连接
│   │   ├── layouts/         # 布局组件（NavBar）
│   │   ├── router/          # 路由配置
│   │   ├── stores/          # Pinia 状态管理
│   │   ├── utils/           # 工具函数
│   │   ├── views/           # 页面视图
│   │   └── main.js          # 应用入口
│   └── package.json         # 前端依赖
├── nginx/                   # Nginx 配置（Docker 部署用）
├── docker-compose.yml       # Docker Compose 编排（可选）
├── .gitignore               # Git 忽略规则
├── CodeWiki.md              # 项目代码 Wiki 文档
└── 项目说明.md              # 项目说明文档
```

---

## 3. 后端架构

### 3.1 分层架构

后端采用经典的四层架构：

```
┌─────────────────────────────────────┐
│         Routers (路由层)             │
│  处理 HTTP 请求、参数校验、响应封装    │
├─────────────────────────────────────┤
│        Services (服务层)             │
│  业务逻辑实现、数据处理、规则校验      │
├─────────────────────────────────────┤
│         Models (模型层)              │
│  SQLAlchemy ORM 模型、数据库表映射    │
├─────────────────────────────────────┤
│          Core (核心层)               │
│  配置管理、数据库连接、依赖注入        │
└─────────────────────────────────────┘
```

### 3.2 核心配置模块 (core/)

#### 3.2.1 config.py - 配置管理

**文件路径**：[config.py](file:///f:/wbe/DZ/backend/core/config.py)

**功能说明**：
- 基于 `pydantic-settings` 的类型安全配置管理
- 从 `.env` 文件自动加载环境变量
- 支持 SQLite、Redis、DeepSeek、阿里云 TTS、微信等配置项
- 数据库默认零配置，无需任何环境变量即可启动

**配置项列表**：

| 配置项 | 类型 | 默认值 | 说明 |
|--------|------|--------|------|
| SQLITE_DB_PATH | str | {项目根}/data/kukutype.db | SQLite 数据库文件路径（自动创建目录） |
| REDIS_URL | str | redis://localhost:6379/0 | Redis 连接地址（可选） |
| DEEPSEEK_API_KEY | Optional[str] | None | DeepSeek API 密钥 |
| DEEPSEEK_API_URL | str | https://api.deepseek.com/v1/chat/completions | DeepSeek API 地址 |
| ALIBABA_TTS_ACCESS_KEY | Optional[str] | None | 阿里云 TTS AccessKey |
| ALIBABA_TTS_SECRET_KEY | Optional[str] | None | 阿里云 TTS SecretKey |
| WECHAT_APP_ID | Optional[str] | None | 微信 AppID |
| WECHAT_APP_SECRET | Optional[str] | None | 微信 AppSecret |

#### 3.2.2 database.py - 数据库连接

**文件路径**：[database.py](file:///f:/wbe/DZ/backend/core/database.py)

**功能说明**：
- 异步数据库连接配置
- SQLAlchemy 2.0 异步模式
- 使用 `aiosqlite` 作为 SQLite 异步驱动
- 启动时自动创建数据库文件目录
- 通过 `event.listens_for` 在每个新连接上设置 PRAGMA：
  - `PRAGMA foreign_keys=ON`：启用外键约束（SQLite 默认关闭）
  - `PRAGMA journal_mode=WAL`：开启 WAL 写前日志，提升并发读写性能

**核心组件**：

| 组件 | 类型 | 说明 |
|------|------|------|
| DATABASE_URL | str | sqlite+aiosqlite:/// 数据库连接字符串 |
| _ensure_db_dir() | function | 确保数据库文件目录存在 |
| async_engine | AsyncEngine | 异步数据库引擎（check_same_thread=False） |
| AsyncSessionLocal | sessionmaker | 异步会话工厂 |
| Base | DeclarativeMeta | ORM 模型基类 |
| get_db() | AsyncGenerator | 数据库会话依赖注入 |

### 3.3 数据模型层 (models/)

共包含 **11 个数据模型**，定义在 [models/__init__.py](file:///f:/wbe/DZ/backend/models/__init__.py) 中统一导出。

#### 3.3.1 User - 用户模型

**文件路径**：[user.py](file:///f:/wbe/DZ/backend/models/user.py)

**表名**：`users`

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | Integer | PK, index | 主键 |
| username | String(50) | Unique, index, NOT NULL | 用户名 |
| password_hash | String(255) | Nullable | 密码哈希 |
| wx_openid | String(50) | Unique, Nullable | 微信 OpenID |
| nickname | String(50) | NOT NULL, default="User" | 昵称 |
| avatar_url | String(255) | Nullable | 头像 URL |
| role | Enum(UserRole) | default=guest | 用户角色 |
| settings | JSON | Nullable, default={} | 用户设置 |
| created_at | DateTime | server_default=now() | 创建时间 |

**用户角色枚举 (UserRole)**：
- `guest` - 游客
- `registered` - 注册用户
- `vip` - VIP 用户

**关联关系**：
- articles: 一对多（用户发布的文章）
- scores: 一对多（用户的打字成绩）
- mistakes: 一对多（用户的错误字符记录）
- favorites: 一对多（用户的文章收藏）
- stats: 一对一（用户统计数据）

#### 3.3.2 Article - 文章模型

**文件路径**：[article.py](file:///f:/wbe/DZ/backend/models/article.py)

**表名**：`articles`

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | Integer | PK, index | 主键 |
| title | String(200) | NOT NULL | 标题 |
| content | Text | NOT NULL | 内容 |
| lang | Enum(ArticleLanguage) | NOT NULL | 语言（en/cn） |
| category_id | Integer | FK(article_categories.id) | 分类 ID |
| author_id | Integer | FK(users.id) | 作者 ID |
| is_public | Boolean | default=True | 是否公开 |
| difficulty | Enum(ArticleDifficulty) | Nullable | 难度（easy/medium/hard） |
| char_count | Integer | NOT NULL | 字符数 |
| word_count | Integer | NOT NULL | 词数 |
| ai_generated | Boolean | default=False | 是否 AI 生成 |
| ai_prompt | Text | Nullable | AI 生成提示词 |
| practice_type | Enum(ArticlePracticeType) | default=general | 练习类型 |
| created_at | DateTime | server_default=now() | 创建时间 |

**练习类型枚举 (ArticlePracticeType)**：
- `general` - 通用打字
- `pinyin` - 拼音输入
- `punctuation` - 标点符号
- `long_sentence` - 长句输入
- `english_tech` - 英文技术术语

**关联关系**：
- category: 多对一（文章分类）
- author: 多对一（作者）
- favorites: 一对多（收藏记录）

#### 3.3.3 Score - 成绩模型

**文件路径**：[score.py](file:///f:/wbe/DZ/backend/models/score.py)

**表名**：`scores`

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | Integer | PK, index | 主键 |
| user_id | Integer | FK(users.id) | 用户 ID |
| article_id | Integer | FK(articles.id) | 文章 ID |
| test_type | Enum(TestType) | NOT NULL | 测试类型（en/cn/group） |
| duration | Integer | NOT NULL | 用时（秒） |
| wpm | Integer | NOT NULL | 速度（字/分钟） |
| accuracy | Float | NOT NULL | 准确率（%） |
| error_chars | JSON | Nullable | 错误字符统计 |
| typed_text | Text | Nullable | 输入的文本 |
| created_at | DateTime | server_default=now() | 创建时间 |

**关联关系**：
- user: 多对一（用户）
- article: 多对一（文章）

#### 3.3.4 Competition - 竞赛模型

**文件路径**：[competition.py](file:///f:/wbe/DZ/backend/models/competition.py)

**表名**：`competitions`

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | Integer | PK, index | 主键 |
| room_code | String(20) | Unique, NOT NULL | 房间号 |
| creator_id | Integer | FK(users.id) | 创建者 ID |
| article_id | Integer | FK(articles.id) | 文章 ID |
| duration | Integer | NOT NULL | 时长（分钟） |
| status | Enum(CompetitionStatus) | default=waiting | 状态 |
| ai_supervisor | Boolean | default=False | AI 监督 |
| created_at | DateTime | server_default=now() | 创建时间 |
| started_at | DateTime | Nullable | 开始时间 |
| finished_at | DateTime | Nullable | 结束时间 |

**竞赛状态枚举 (CompetitionStatus)**：
- `waiting` - 等待中
- `running` - 进行中
- `finished` - 已结束

#### 3.3.5 CompetitionPlayer - 竞赛玩家模型

**文件路径**：[competition.py](file:///f:/wbe/DZ/backend/models/competition.py)

**表名**：`competition_players`

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | Integer | PK, index | 主键 |
| competition_id | Integer | FK(competitions.id) | 竞赛 ID |
| user_id | Integer | FK(users.id) | 用户 ID |
| wpm | Integer | Nullable | 速度 |
| accuracy | Float | Nullable | 准确率 |
| rank | Integer | Nullable | 排名 |
| behavior_log | JSON | Nullable | 行为日志 |
| joined_at | DateTime | server_default=now() | 加入时间 |

#### 3.3.6 其他模型

| 模型 | 文件 | 表名 | 说明 |
|------|------|------|------|
| MistakeFocus | [mistake_focus.py](file:///f:/wbe/DZ/backend/models/mistake_focus.py) | mistake_focus | 错误字符统计 |
| ArticleCategory | [article_category.py](file:///f:/wbe/DZ/backend/models/article_category.py) | article_categories | 文章分类 |
| ArticleFavorite | [article_favorite.py](file:///f:/wbe/DZ/backend/models/article_favorite.py) | article_favorites | 文章收藏 |
| Friend | [friend.py](file:///f:/wbe/DZ/backend/models/friend.py) | friends | 好友关系 |
| Message | [message.py](file:///f:/wbe/DZ/backend/models/message.py) | messages | 消息 |
| UserStats | [user_stats.py](file:///f:/wbe/DZ/backend/models/user_stats.py) | user_stats | 用户统计数据 |
| DailyChallenge | [daily_challenge.py](file:///f:/wbe/DZ/backend/models/daily_challenge.py) | daily_challenges | 每日挑战记录 |

### 3.4 业务服务层 (services/)

#### 3.4.1 AIClient - AI 客户端服务

**文件路径**：[ai_client.py](file:///f:/wbe/DZ/backend/services/ai_client.py)

**类名**：`AIClient`

**功能说明**：
- 统一的 AI 大模型调用接口
- 支持 DeepSeek（云端 API）和 Ollama（本地模型）两种 Provider
- 自动处理 Ollama 响应格式清理（移除 Markdown 代码块）
- 连接测试功能

**核心方法**：

| 方法 | 参数 | 返回值 | 说明 |
|------|------|--------|------|
| `__init__(ai_config)` | ai_config: Dict | - | 初始化客户端 |
| `chat_completion(messages, temperature)` | messages: List[Dict], temperature: float | Optional[str] | 统一的聊天完成接口 |
| `test_connection()` | - | Dict[str, Any] | 测试连接是否正常 |
| `_call_deepseek(messages, temperature)` | messages: List[Dict], temperature: float | Optional[str] | 调用 DeepSeek API |
| `_call_ollama(messages, temperature)` | messages: List[Dict], temperature: float | Optional[str] | 调用 Ollama 本地模型 |
| `_clean_ollama_response(content)` | content: str | str | 清理 Ollama 响应格式 |
| `_normalize_ollama_url(base_url)` | base_url: str | str | 规范化 Ollama URL |
| `_validate_config()` | - | - | 验证配置参数 |

**支持的 AI 函数**：

| 函数 | 功能 |
|------|------|
| `build_analyze_prompt(stats)` | 构建打字分析提示词 |
| `build_exercise_prompt(mistakes, test_type, word_count)` | 构建针对性练习提示词 |
| `generate_text(...)` | 生成指定类型文本 |
| `generate_mistake_exercise(wrong_words, length)` | 生成错字练习 |
| `rate_difficulty(content)` | 评估文本难度 |
| `get_hint(word)` | 获取字词练习提示 |
| `generate_diagnosis(...)` | 生成打字诊断报告 |
| `compare_users(user_id)` | 用户对比分析 |
| `rewrite_text(text, style)` | 文本风格改写 |

#### 3.4.2 RaceService - 竞赛房间管理服务

**文件路径**：[race_service.py](file:///f:/wbe/DZ/backend/services/race_service.py)

**类名**：`RaceService`

**功能说明**：
- 实时打字竞赛房间管理
- 内存存储房间状态（非数据库持久化）
- 支持创建/加入/离开房间、开始比赛、进度同步
- 支持断线重连（30秒超时）
- 自动清理过期房间（5分钟）

**房间状态**：
- `WAITING` - 等待中
- `READY` - 准备就绪（≥2人）
- `PLAYING` - 比赛进行中
- `FINISHED` - 比赛已结束

**核心方法**：

| 方法 | 参数 | 返回值 | 说明 |
|------|------|--------|------|
| `create_room(player_id, nickname, ws)` | player_id, nickname, ws | Dict | 创建新房间 |
| `join_room(room_id, player_id, nickname, ws)` | room_id, player_id, nickname, ws | (room, error_msg) | 加入房间 |
| `leave_room(player_id)` | player_id | Optional[Dict] | 离开房间 |
| `start_game(player_id)` | player_id | Optional[str] | 开始比赛 |
| `update_progress(player_id, progress, speed)` | player_id, progress, speed | - | 更新玩家进度 |
| `player_finish(player_id, final_text, total_time)` | player_id, final_text, total_time | Optional[Dict] | 玩家完成比赛 |
| `enter_room(room_id, player_id, ws)` | room_id, player_id, ws | (room, error_msg) | 进入已加入的房间 |
| `reconnect_player(player_id, ws)` | player_id, ws | (room, error_msg) | 断线重连 |
| `broadcast(room_id, message, exclude_player_id)` | room_id, message, exclude | - | 广播消息 |
| `check_all_finished(room_id)` | room_id | bool | 检查是否全部完成 |
| `start_cleanup()` | - | - | 启动清理任务 |

**单例实例**：`race_service = RaceService()`

#### 3.4.3 其他服务

| 服务 | 文件 | 功能 |
|------|------|------|
| article_service | [article_service.py](file:///f:/wbe/DZ/backend/services/article_service.py) | 文章 CRUD、分页查询 |
| auth_service | [auth_service.py](file:///f:/wbe/DZ/backend/services/auth_service.py) | 用户创建、游客用户生成 |
| score_service | [score_service.py](file:///f:/wbe/DZ/backend/services/score_service.py) | 成绩提交、排行榜、错误统计 |
| competition_service | [competition_service.py](file:///f:/wbe/DZ/backend/services/competition_service.py) | 竞赛业务逻辑 |
| tts_service | [tts_service.py](file:///f:/wbe/DZ/backend/services/tts_service.py) | 文本转语音服务 |
| prompt_templates | [prompt_templates.py](file:///f:/wbe/DZ/backend/services/prompt_templates.py) | 提示词模板库 |

### 3.5 API 路由层 (routers/)

#### 3.5.1 路由总览

| 路由文件 | 前缀 | 标签 | 功能 |
|----------|------|------|------|
| [ai.py](file:///f:/wbe/DZ/backend/routers/ai.py) | /api/ai | ai | AI 分析、练习生成、连接测试 |
| [articles.py](file:///f:/wbe/DZ/backend/routers/articles.py) | /api/articles | articles | 文章列表、详情、创建 |
| [typing.py](file:///f:/wbe/DZ/backend/routers/typing.py) | /api/typing | typing | 成绩提交、排行榜、错误统计 |
| [competitions.py](file:///f:/wbe/DZ/backend/routers/competitions.py) | /api/competitions | competitions | 竞赛管理 |
| [pinyin_practice.py](file:///f:/wbe/DZ/backend/routers/pinyin_practice.py) | /api/pinyin-practice | - | 拼音练习接口 |
| [listening_typing.py](file:///f:/wbe/DZ/backend/routers/listening_typing.py) | /api | - | 听声打字接口 |

#### 3.5.2 WebSocket 接口

**定义位置**：[main.py](file:///f:/wbe/DZ/backend/main.py#L32-L231)

| 端点 | 说明 |
|------|------|
| `/ws/competition/{room_id}` | 竞赛房间 WebSocket（旧版，简单转发） |
| `/ws/race/{client_id}` | 打字竞赛 WebSocket（新版，完整功能） |

**WebSocket 消息协议**：

所有消息采用 JSON 格式，包含 `event` 和 `data` 两个字段：

```json
{
  "event": "事件名称",
  "data": { ... }
}
```

**支持的事件列表**：

| 事件 | 方向 | 说明 |
|------|------|------|
| ping | C→S | 心跳检测 |
| pong | S→C | 心跳响应 |
| create_room | C→S | 创建房间 |
| room_created | S→C | 房间创建成功 |
| join_room | C→S | 加入房间 |
| room_joined | S→C | 加入房间成功（广播） |
| enter_room | C→S | 进入已加入的房间 |
| reconnect | C→S | 断线重连 |
| start_game | C→S | 开始比赛（房主） |
| game_started | S→C | 比赛开始（广播） |
| typing_progress | C→S | 打字进度更新 |
| progress_update | S→C | 进度更新广播 |
| player_finish | C→S | 玩家完成比赛 |
| player_finished | S→C | 玩家完成广播 |
| game_over | S→C | 比赛结束（广播） |
| leave_room | C→S | 离开房间 |
| player_left | S→C | 玩家离开广播 |
| error | S→C | 错误消息 |

### 3.6 数据模式层 (schemas/)

基于 Pydantic 的请求/响应数据验证模式。

| 模式文件 | 包含模式 | 用途 |
|----------|----------|------|
| [ai.py](file:///f:/wbe/DZ/backend/schemas/ai.py) | AIConfig, AnalyzeTypingRequest, AnalyzeTypingResponse 等 | AI 相关接口数据验证 |
| [article.py](file:///f:/wbe/DZ/backend/schemas/article.py) | ArticleCreate, ArticleResponse, ArticleListResponse | 文章相关接口数据验证 |
| [user.py](file:///f:/wbe/DZ/backend/schemas/user.py) | UserCreate, UserResponse | 用户相关接口数据验证 |
| [score.py](file:///f:/wbe/DZ/backend/schemas/score.py) | ScoreCreate, ScoreResponse, ScoreListResponse | 成绩相关接口数据验证 |
| [competition.py](file:///f:/wbe/DZ/backend/schemas/competition.py) | - | 竞赛相关接口数据验证 |
| [listening_typing.py](file:///f:/wbe/DZ/backend/schemas/listening_typing.py) | - | 听声打字接口数据验证 |

#### 3.6.1 ScoreBase 数据清洗验证器（422 修复关键）

**文件路径**：[score.py](file:///f:/wbe/DZ/backend/schemas/score.py)

为兼容前端脏数据、避免成绩提交返回 422 错误，`ScoreBase` 通过 `@field_validator(mode='before')` 在数据进入模型前进行预处理：

| 验证器 | 作用字段 | 处理逻辑 |
|--------|----------|----------|
| `parse_article_id` | article_id | 处理 None / 空字符串 / 字符串数字，统一转换为 int 或 None |
| `clean_error_chars` | error_chars | 过滤 None 与非字典元素，规范化 char/count 字段，避免 null 元素导致 422 |
| `parse_accuracy` | accuracy | 支持 "100%" / "0.95" 等字符串格式，转换为 float |
| `normalize_test_type` | test_type | 无效值统一回退为 `'cn'`，避免 KeyError |

> 设计原则：在数据边界（API 入口）做一次宽松的清洗，避免后端服务层因类型问题抛出 422，提升开源项目对前端各类实现的容错性。

### 3.7 应用入口 (main.py)

**文件路径**：[main.py](file:///f:/wbe/DZ/backend/main.py)

**核心功能**：
- FastAPI 应用实例创建与配置
- CORS 中间件配置（允许所有来源）
- 路由注册
- WebSocket 端点定义
- 启动事件（竞赛房间清理任务）

**启动流程**：
1. 创建 FastAPI 应用实例
2. 配置 CORS 中间件
3. 注册 startup 事件（启动清理任务）
4. 包含各路由模块
5. 定义 WebSocket 端点
6. 启动 Uvicorn 服务器

---

## 4. 前端架构

### 4.1 技术栈

| 技术 | 版本 | 用途 |
|------|------|------|
| Vue.js | ^3.4.21 | 前端框架（Composition API） |
| Vite | ^5.1.4 | 构建工具 |
| Vue Router | ^4.3.0 | 路由管理 |
| Pinia | ^2.1.7 | 状态管理 |
| Element Plus | ^2.14.2 | UI 组件库 |
| Axios | ^1.6.7 | HTTP 客户端 |
| ECharts | ^5.5.0 | 图表库 |
| Sass | ^1.70.0 | CSS 预处理器 |
| TypeScript | - | 类型支持（部分模块） |

### 4.2 目录结构

```
frontend/src/
├── api/
│   └── index.js           # API 接口封装
├── components/                # 公共组件
│   ├── TypingPractice.vue
│   └── ResultModal.vue
├── composables/                # 组合式函数（按职责分子目录）
│   ├── keyboard/
│   │   ├── useKeyboard.ts
│   │   └── useTimer.ts
│   ├── storage/
│   │   └── useStorage.js
│   └── websocket/
│       └── useRaceWebSocket.js
├── layouts/
│   └── NavBar.vue              # 导航栏布局组件
├── router/
│   └── index.js                # 路由配置
├── stores/                     # Pinia 状态
│   ├── typing.js
│   ├── keyboardPractice.ts
│   └── aiLab.js
├── utils/                 # 工具函数
│   ├── sanitize.js
│   └── typing.ts
├── views/                     # 页面视图
│   ├── home/Home.vue
│   ├── typing/
│   │   ├── Typing.vue
│   │   ├── BasicKeyboard.vue
│   │   ├── FingerKeyboard.vue
│   │   ├── PinyinKeyboard.vue
│   │   ├── WubiKeyboard.vue
│   │   └── components/
│   │       └── VirtualKeyboard.vue
│   ├── competition/
│   │   ├── Competition.vue
│   │   ├── CompetitionRoom.vue
│   │   └── components/
│   │       ├── PlayerCard.vue
│   │       └── CountdownOverlay.vue
│   ├── ranking/Rankings.vue
│   ├── profile/Profile.vue
│   ├── articles/Articles.vue
│   ├── ai/
│   │   ├── AILab.vue
│   │   ├── TypingAI.vue
│   │   └── components/
│   │       ├── AIDiagnosis.vue
│   │       ├── AISettingsDrawer.vue
│   │       ├── DashboardHeader.vue
│   │       ├── QuickActions.vue
│   │       ├── RadarChart.vue
│   │       ├── StatsOverview.vue
│   │       └── WordCloud.vue
│   └── settings/Settings.vue
├── App.vue                     # 根组件
└── main.js                     # 应用入口
```

### 4.3 应用入口

#### 4.3.1 main.js

**文件路径**：[main.js](file:///f:/wbe/DZ/frontend/src/main.js)

**初始化流程**：
1. 创建 Vue 应用实例
2. 创建 Pinia 状态管理实例
3. 安装 Vue Router
4. 安装 Element Plus
5. 挂载到 #app 元素

#### 4.3.2 App.vue

**文件路径**：[App.vue](file:///f:/wbe/DZ/frontend/src/App.vue)

**布局结构**：
- 左侧侧边栏（NavBar 导航组件）
- 右侧主内容区域（router-view）

**全局样式**：
- 字体：Inter, system-ui 等无衬线字体
- 背景色：#F9FAFB（浅灰）
- 文字色：#111827（深灰）
- 自定义滚动条样式

### 4.4 路由配置

**文件路径**：[router/index.js](file:///f:/wbe/DZ/frontend/src/router/index.js)

**路由表**：

| 路径 | 名称 | 组件 | 说明 |
|------|------|------|------|
| / | Home | Home.vue | 首页 |
| /typing | Typing | Typing.vue | 打字测试 |
| /typing/ai | TypingAI | TypingAI.vue | AI 打字练习 |
| /competition | Competition | Competition.vue | 竞赛大厅 |
| /competition/:id | CompetitionRoom | CompetitionRoom.vue | 竞赛房间 |
| /keyboard/basic | BasicKeyboard | BasicKeyboard.vue | 基础键位练习 |
| /keyboard/finger | FingerKeyboard | FingerKeyboard.vue | 指法练习 |
| /keyboard/pinyin | PinyinKeyboard | PinyinKeyboard.vue | 拼音练习 |
| /keyboard/wubi | WubiKeyboard | WubiKeyboard.vue | 听声打字 |
| /rankings | Rankings | Rankings.vue | 排行榜 |
| /profile | Profile | Profile.vue | 个人中心 |
| /articles | Articles | Articles.vue | 文章库 |
| /ai-lab | AILab | AILab.vue | AI 实验室 |
| /settings | Settings | Settings.vue | AI 设置 |

### 4.5 API 层

**文件路径**：[api/index.js](file:///f:/wbe/DZ/frontend/src/api/index.js)

**Axios 实例配置**：
- baseURL: `/api`
- timeout: 120000ms (120秒)
- 响应拦截器自动解包 `response.data`

**API 模块划分**：

| 模块 | 方法 | 说明 |
|------|------|------|
| articles | list, create, get | 文章管理 |
| typing | submitScore, getUserScores, getTodayRankings, getWeekRankings, getMistakes | 打字成绩与排名 |
| ai | generateText, generateMistakeExercise, rateDifficulty, getHint, diagnosis, compare, rewrite, tts, analyzeTyping, generateExerciseFromMistakes, testConnection | AI 功能 |
| competitions | list, create, get, join, start | 竞赛管理 |
| pinyinPractice | getStages, getExercises, createCustomExercise, getValidChars | 拼音练习 |
| listeningTyping | getMaterials, getMaterial, getAudio, createMaterial, deleteMaterial | 听声打字 |

### 4.6 状态管理 (stores/)

#### 4.6.1 useTypingStore - 打字状态

**文件路径**：[stores/typing.js](file:///f:/wbe/DZ/frontend/src/stores/typing.js)

**状态**：

| 状态 | 类型 | 说明 |
|------|------|------|
| currentArticle | ref(null) | 当前文章 |
| typedText | ref('') | 已输入文本 |
| startTime | ref(null) | 开始时间 |
| isTyping | ref(false) | 是否正在打字 |
| errorPositions | ref(Set) | 错误位置集合 |
| errorCount | ref(0) | 错误次数 |
| progress | ref(0) | 进度 |
| wpm | ref(0) | 速度 |
| accuracy | ref(100) | 准确率 |

**核心方法**：

| 方法 | 说明 |
|------|------|
| setArticle(article) | 设置当前文章并重置状态 |
| startTyping() | 开始打字 |
| stopTyping() | 停止打字 |
| typeChar(char) | 输入字符 |
| deleteChar() | 删除字符 |
| resetTyping() | 重置打字状态 |
| submitScore() | 提交成绩到后端 |

#### 4.6.2 useKeyboardPracticeStore - 键位练习状态

**文件路径**：[stores/keyboardPractice.ts](file:///f:/wbe/DZ/frontend/src/stores/keyboardPractice.ts)

**功能说明**：
管理键位练习模块的状态，包括难度等级、关卡进度、最佳成绩等，支持按难度等级独立存储进度数据。

**难度等级配置**：

| 等级 | ID | 准确率阈值 | WPM 阈值 | 序列长度 | 说明 |
|------|----|-----------|----------|---------|------|
| 初级 | easy | 70% | 15 | 15-25 | 适合初学者入门 |
| 中级 | medium | 85% | 25 | 25-40 | 适合有一定基础的用户 |
| 高级 | hard | 95% | 35 | 35-50 | 挑战打字高手 |

**核心类型定义**：

| 类型 | 说明 |
|------|------|
| DifficultyConfig | 难度等级配置 |
| LevelConfig | 关卡配置（按键序列） |
| LevelScore | 关卡成绩记录 |
| StorageData | 存储数据结构 |

**数据持久化**：
- 使用 localStorage 存储进度和成绩
- 按难度等级独立存储解锁进度
- 记录每关最佳成绩（准确率、WPM、用时）

### 4.7 组合式函数 (composables/)

#### 4.7.1 useStorage.js - 本地存储与提示

**文件路径**：[composables/useStorage.js](file:///f:/wbe/DZ/frontend/src/composables/useStorage.js)

**useLocalStorage(storageKey)**：
- `getAll()` - 获取所有存储数据
- `save(item)` - 保存新数据项
- `remove(id)` - 删除指定项
- `update(id, updates)` - 更新指定项
- `generateId()` - 生成唯一 ID

**useToast()**：
- `showToast(message, type, duration)` - 显示提示
- `hideToast()` - 隐藏提示
- `cleanup()` - 清理定时器

**formatRelativeTime(timestamp)**：
- 格式化相对时间（刚刚、X分钟前、X小时前等）

#### 4.7.2 useRaceWebSocket.js - 竞赛 WebSocket 连接

**文件路径**：[composables/useRaceWebSocket.js](file:///f:/wbe/DZ/frontend/src/composables/useRaceWebSocket.js)

**功能说明**：
封装竞赛房间的 WebSocket 连接管理，支持自动重连、心跳检测、消息收发。

**响应式状态**：

| 状态 | 类型 | 说明 |
|------|------|------|
| ws | ref | WebSocket 实例 |
| players | ref([]) | 玩家列表 |
| roomState | ref('WAITING') | 房间状态 |
| gameText | ref('') | 比赛文本 |
| countdown | ref(0) | 倒计时 |
| gameStarted | ref(false) | 比赛是否开始 |
| results | ref([]) | 比赛结果 |
| winnerId | ref(null) | 获胜者 ID |
| error | ref('') | 错误信息 |
| roomId | ref('') | 房间 ID |
| playerId | ref('') | 玩家 ID |
| isConnected | ref(false) | 是否已连接 |

**核心方法**：

| 方法 | 说明 |
|------|------|
| connect() | 建立 WebSocket 连接 |
| disconnect() | 断开连接 |
| sendMessage(event, data) | 发送消息 |
| createRoom(nickname) | 创建房间 |
| joinRoom(roomId, nickname) | 加入房间 |
| enterRoom(roomId) | 进入已加入的房间 |
| startGame() | 开始比赛 |
| updateProgress(progress, speed) | 更新打字进度 |
| playerFinish(finalText, totalTime) | 完成比赛 |
| leaveRoom() | 离开房间 |
| handleMessage(message) | 处理接收的消息 |

**重连机制**：
- 最大重连次数：3 次
- 重连间隔：2 秒
- 心跳间隔：30 秒

#### 4.7.3 其他 composables

| 文件 | 导出 | 功能 |
|------|------|------|
| [useKeyboard.ts](file:///f:/wbe/DZ/frontend/src/composables/keyboard/useKeyboard.ts) | - | 键盘快捷键处理 |
| [useTimer.ts](file:///f:/wbe/DZ/frontend/src/composables/keyboard/useTimer.ts) | - | 计时器逻辑 |

### 4.8 核心组件

#### 4.8.1 TypingPractice - 打字练习组件

**文件路径**：[components/TypingPractice.vue](file:///f:/wbe/DZ/frontend/src/components/TypingPractice.vue)

**功能说明**：
可复用的打字练习核心组件，提供完整的打字练习功能。

**Props**：

| 属性 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| text | String | '' | 练习文本内容 |
| article | Object | null | 当前文章对象 |
| showControls | Boolean | true | 是否显示控制按钮 |
| showNewTextButton | Boolean | false | 是否显示换一篇按钮 |
| showAdvancedStats | Boolean | true | 是否显示高级统计 |
| dialogWidth | String | '550px' | 结果弹窗宽度 |
| disableShortcuts | Boolean | false | 是否禁用快捷键 |
| showAiAnalysisButton | Boolean | true | 是否显示 AI 分析按钮 |

**Emits**：

| 事件 | 参数 | 说明 |
|------|------|------|
| complete | stats | 练习完成时触发 |
| reset | - | 重置练习时触发 |
| loadNew | - | 加载新文本时触发 |
| statsUpdate | stats | 统计数据更新时触发 |
| typingStart | - | 输入开始时触发 |
| aiAnalysis | stats, articleId, practiceType | 点击 AI 分析时触发 |

**核心功能**：
- 文本分组显示（按行自适应宽度）
- 实时字符对比（正确绿色、错误红色）
- 防作弊（禁用粘贴、剪切、右键菜单）
- 暂停/继续功能
- 进度条显示
- 高级统计（退格次数、首次正确率、速度对比等）
- AI 分析集成
- 键盘快捷键（Ctrl+R 重置、Ctrl+N 换篇、Esc 暂停）
- 响应式布局（ResizeObserver 监听宽度变化）

#### 4.8.2 ResultModal - 结果弹窗组件

**文件路径**：[components/ResultModal.vue](file:///f:/wbe/DZ/frontend/src/components/ResultModal.vue)

**功能说明**：
打字测试结果弹窗，展示成绩统计、AI 分析、生成练习等功能。

**Props**：

| 属性 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| show | Boolean | false | 是否显示 |
| stats | Object | - | 成绩统计数据 |
| articleId | Number | null | 文章 ID |
| practiceType | String | 'general' | 练习类型 |

**核心功能**：
- 基础统计展示（WPM、准确率、用时、错误次数）
- 错误字符统计列表
- AI 分析结果展示（总体评价、优势、待改进、建议、详细报告）
- 针对性练习生成
- 开始练习跳转

#### 4.8.3 VirtualKeyboard - 虚拟键盘组件

**文件路径**：[typing/components/VirtualKeyboard.vue](file:///f:/wbe/DZ/frontend/src/views/typing/components/VirtualKeyboard.vue)

**功能说明**：
虚拟键盘展示组件，用于键位练习时显示键盘布局和按键高亮提示。

**核心功能**：
- 标准 QWERTY 键盘布局展示
- 按键高亮提示（当前需要按下的键）
- 指法分区颜色标识
- 按键状态反馈（按下/释放）

#### 4.8.4 其他组件

| 组件 | 文件 | 说明 |
|------|------|------|
| NavBar | [layouts/NavBar.vue](file:///f:/wbe/DZ/frontend/src/layouts/NavBar.vue) | 导航栏布局组件 |
| PlayerCard | [competition/components/PlayerCard.vue](file:///f:/wbe/DZ/frontend/src/views/competition/components/PlayerCard.vue) | 玩家信息卡片 |
| CountdownOverlay | [competition/components/CountdownOverlay.vue](file:///f:/wbe/DZ/frontend/src/views/competition/components/CountdownOverlay.vue) | 倒计时遮罩层 |
| VirtualKeyboard | [typing/components/VirtualKeyboard.vue](file:///f:/wbe/DZ/frontend/src/views/typing/components/VirtualKeyboard.vue) | 虚拟键盘组件 |

### 4.9 页面视图 (views/)

#### 4.9.1 首页

**文件路径**：[views/home/Home.vue](file:///f:/wbe/DZ/frontend/src/views/home/Home.vue)

**功能说明**：
项目首页，展示功能入口、快速开始按钮、平台特色介绍。

#### 4.9.2 打字练习

**文件路径**：[views/typing/Typing.vue](file:///f:/wbe/DZ/frontend/src/views/typing/Typing.vue)

**功能说明**：
标准打字测试页面，支持中英文文章选择、难度筛选、成绩统计。

#### 4.9.3 键位练习系列

| 页面 | 文件 | 说明 |
|------|------|------|
| 基础键位 | [BasicKeyboard.vue](file:///f:/wbe/DZ/frontend/src/views/typing/BasicKeyboard.vue) | 基础键位练习，初级指法训练 |
| 指法练习 | [FingerKeyboard.vue](file:///f:/wbe/DZ/frontend/src/views/typing/FingerKeyboard.vue) | 十根手指分工练习 |
| 拼音练习 | [PinyinKeyboard.vue](file:///f:/wbe/DZ/frontend/src/views/typing/PinyinKeyboard.vue) | 拼音输入模拟练习 |
| 听声打字 | [WubiKeyboard.vue](file:///f:/wbe/DZ/frontend/src/views/typing/WubiKeyboard.vue) | 听声打字练习（音频驱动） |

#### 4.9.4 竞赛模块

| 页面 | 文件 | 说明 |
|------|------|------|
| 竞赛大厅 | [Competition.vue](file:///f:/wbe/DZ/frontend/src/views/competition/Competition.vue) | 竞赛列表、创建/加入房间 |
| 竞赛房间 | [CompetitionRoom.vue](file:///f:/wbe/DZ/frontend/src/views/competition/CompetitionRoom.vue) | 实时竞赛房间 |

#### 4.9.5 其他页面

| 页面 | 文件 | 说明 |
|------|------|------|
| 排行榜 | [Rankings.vue](file:///f:/wbe/DZ/frontend/src/views/ranking/Rankings.vue) | 今日/本周打字排名 |
| 个人中心 | [Profile.vue](file:///f:/wbe/DZ/frontend/src/views/profile/Profile.vue) | 用户信息、成绩记录 |
| 文章库 | [Articles.vue](file:///f:/wbe/DZ/frontend/src/views/articles/Articles.vue) | 文章管理、自定义文章 |
| AI 实验室 | [AILab.vue](file:///f:/wbe/DZ/frontend/src/views/ai/AILab.vue) | AI 功能合集 |
| AI 打字 | [TypingAI.vue](file:///f:/wbe/DZ/frontend/src/views/ai/TypingAI.vue) | AI 驱动的打字练习 |
| 设置 | [Settings.vue](file:///f:/wbe/DZ/frontend/src/views/settings/Settings.vue) | AI 配置、系统设置 |

### 4.10 工具函数 (utils/)

#### 4.10.1 sanitize.js - 内容安全过滤

**文件路径**：[utils/sanitize.js](file:///f:/wbe/DZ/frontend/src/utils/sanitize.js)

**功能说明**：
提供文本内容的安全过滤、清理和验证功能。

**核心函数**：

| 函数 | 参数 | 返回值 | 说明 |
|------|------|--------|------|
| `detectDangerousContent(text)` | text: string | { isSafe, warnings, dangers } | 检测危险内容 |
| `escapeHtml(text)` | text: string | string | 转义 HTML 特殊字符 |
| `removeHtmlTags(text)` | text: string | string | 移除所有 HTML 标签 |
| `removeControlCharacters(text)` | text: string | string | 移除控制字符 |
| `removeInvisibleCharacters(text)` | text: string | string | 移除不可见字符 |
| `unifyNewlines(text)` | text: string | string | 统一换行符为 \n |
| `normalizeWhitespace(text, removeEmptyLines)` | text, removeEmptyLines | string | 规范化空白字符 |
| `countValidChars(text, lang)` | text, lang | number | 计算有效字符数 |
| `sanitizeText(text, options)` | text, options | { success, text, error, ... } | 安全过滤文本 |
| `sanitizeTitle(title, maxLength)` | title, maxLength | Object | 标题快速过滤 |
| `sanitizeContent(content, lang, maxLength, minValidChars)` | content, lang, ... | Object | 文章内容过滤 |
| `sanitizePinyinText(text, maxLength, minValidChars)` | text, ... | Object | 拼音文本过滤 |

**过滤功能**：
- HTML 标签移除
- XSS 防护
- 控制字符移除
- 空白规范化
- 长度限制
- 危险内容检测

#### 4.10.2 typing.ts - 打字统计工具

**文件路径**：[utils/typing.ts](file:///f:/wbe/DZ/frontend/src/utils/typing.ts)

**功能说明**：
打字统计相关的类型定义、配置常量和工具函数。

**核心类型**：

| 类型 | 说明 |
|------|------|
| TextGroup | 文本分组（行）数据结构 |
| TypingStats | 打字统计数据（含高级统计） |

**配置常量 (TYPING_CONFIG)**：

| 配置项 | 值 | 说明 |
|--------|----|------|
| TIMER_INTERVAL | 1000ms | 计时器间隔 |
| RETRY_MAX_ATTEMPTS | 3 | 最大重试次数 |
| RETRY_DELAY_MS | 2000ms | 重试延迟 |
| DEFAULT_FONT_SIZE | 16px | 默认字体大小 |
| DEFAULT_FONT_FAMILY | Consolas, Monaco, monospace | 默认字体 |

**工具函数**：

| 函数 | 说明 |
|------|------|
| getCanvasContext() | 获取/创建 Canvas 上下文用于文本测量 |
| measureCharWidth() | 测量单个字符宽度（带缓存） |
| calculateStats() | 计算打字统计数据 |
| groupTextByWidth() | 按宽度分组文本（自动换行） |

### 4.11 Vite 配置

**文件路径**：[vite.config.js](file:///f:/wbe/DZ/frontend/vite.config.js)

**配置项**：

| 配置 | 值 | 说明 |
|------|-----|------|
| plugins | [vue()] | Vue 插件 |
| resolve.alias.@ | src 目录 | 路径别名 |
| server.port | 5173 | 开发服务器端口 |
| server.proxy['/api'] | http://localhost:8000 | API 代理 |
| server.proxy['/ws/race'] | ws://localhost:8000 | WebSocket 代理 |

---

## 5. 数据库设计

### 5.1 数据库迁移

**工具**：Alembic
**迁移目录**：[backend/alembic/](file:///f:/wbe/DZ/backend/alembic/)

**迁移版本**：

| 版本 | 文件 | 说明 |
|------|------|------|
| 0001 | [0001_initial.py](file:///f:/wbe/DZ/backend/alembic/versions/0001_initial.py) | 初始迁移，创建所有基础表 |
| 0002 | [0002_add_practice_type.py](file:///f:/wbe/DZ/backend/alembic/versions/0002_add_practice_type.py) | 为 articles 表添加 practice_type 字段 |
| 0003 | [0003_add_daily_challenges.py](file:///f:/wbe/DZ/backend/alembic/versions/0003_add_daily_challenges.py) | 新增 daily_challenges 表 |

**SQLite 兼容性说明**：
- Enum 类型在 SQLite 自动降级为 VARCHAR + CHECK 约束
- Alembic `env.py` 配置 `render_as_batch=True`，支持 SQLite 的批量表重建（ALTER TABLE 受限场景）
- 开发/开源场景推荐直接使用 `scripts/init_db.py` 初始化，Alembic 仅用于版本演进

**迁移命令**：
```bash
# 升级到最新版本
alembic upgrade head

# 降级到上一个版本
alembic downgrade -1

# 创建新迁移
alembic revision --autogenerate -m "描述"
```

### 5.2 数据表总览

共 **12 张数据表**：

| 表名 | 模型 | 说明 |
|------|------|------|
| users | User | 用户表 |
| articles | Article | 文章表 |
| article_categories | ArticleCategory | 文章分类表 |
| article_favorites | ArticleFavorite | 文章收藏表 |
| scores | Score | 成绩表 |
| mistake_focus | MistakeFocus | 错误字符统计表 |
| competitions | Competition | 竞赛表 |
| competition_players | CompetitionPlayer | 竞赛玩家表 |
| friends | Friend | 好友关系表 |
| messages | Message | 消息表 |
| user_stats | UserStats | 用户统计表 |
| daily_challenges | DailyChallenge | 每日挑战表 |

### 5.3 ER 关系图

```
users (用户表)
  │
  ├── 1:N → articles (文章)
  │        └── N:1 → article_categories (分类)
  ├── 1:N → article_favorites (收藏)
  │        └── N:1 → articles (文章)
  ├── 1:N → scores (成绩)
  │        └── N:1 → articles (文章)
  ├── 1:N → mistake_focus (错误字符)
  ├── 1:1 → user_stats (统计数据)
  ├── 1:N → competitions (创建的竞赛)
  ├── 1:N → competition_players (参赛记录)
  │        └── N:1 → competitions (竞赛)
  ├── 1:N → friends (发起的好友)
  ├── 1:N → friends (收到的好友)
  ├── 1:N → messages (发送的消息)
  └── 1:N → messages (收到的消息)
```

### 5.4 枚举类型

| 枚举名 | 值 | 用途 |
|--------|-----|------|
| UserRole | guest, registered, vip | 用户角色 |
| ArticleLanguage | en, cn | 文章语言 |
| ArticleDifficulty | easy, medium, hard | 文章难度 |
| ArticlePracticeType | general, pinyin, punctuation, long_sentence, english_tech | 练习类型 |
| TestType | en, cn, group | 测试类型 |
| CompetitionStatus | waiting, running, finished | 竞赛状态 |
| FriendStatus | pending, accepted, blocked | 好友状态 |

---

## 6. 核心功能模块

### 6.1 打字练习模块

#### 功能描述
支持中英文打字练习，提供实时速度、准确率统计，错误字符高亮显示。

#### 核心组件
- [TypingPractice.vue](file:///f:/wbe/DZ/frontend/src/components/TypingPractice.vue) - 打字练习核心组件
- [useTypingStore](file:///f:/wbe/DZ/frontend/src/stores/typing.js) - 打字状态管理

#### 功能特性
- 实时字符对比（正确绿色、错误红色下划线）
- 统计指标：速度（字/分钟）、准确率、总字符、正确数、错误数
- 进度条显示
- 暂停/继续功能
- 支持换篇练习
- 练习完成后成绩提交
- 高级统计（退格次数、首次正确率、速度衰减等）
- 防作弊机制（禁用粘贴、剪切、右键菜单）

### 6.2 拼音练习模块

#### 功能描述
模拟中文拼音输入法，支持分阶段渐进式练习。

#### 练习阶段
1. **基础声韵母** - 练习基础音节（ba, pa, ma, chi, shi 等）
2. **整体认读音节** - 练习整体认读音节（yi, wu, yu 等）
3. **常用双字词** - 练习常用双字词精确匹配
4. **易错音辨析** - 平翘舌/前后鼻音易错词练习
5. **短句练习** - 短句输入练习
6. **短文练习** - 短文输入练习

#### 后端支持
- [pinyin_utils.py](file:///f:/wbe/DZ/backend/pinyin_utils.py) - 拼音工具函数
- [pinyin_practice.py](file:///f:/wbe/DZ/backend/routers/pinyin_practice.py) - 拼音练习路由
- 内置 500+ 常用汉字，200+ 常用词汇

### 6.3 实时竞赛模块

#### 功能描述
支持多人实时打字竞赛，通过 WebSocket 实现实时进度同步。

#### 核心服务
- [race_service.py](file:///f:/wbe/DZ/backend/services/race_service.py) - 竞赛房间管理服务

#### 房间状态流转
```
WAITING (等待) → READY (就绪, ≥2人) → PLAYING (比赛中) → FINISHED (已结束)
```

#### 核心机制
- 房间号：6位随机数字
- 最大人数：10人
- 比赛超时：5分钟
- 断线重连：30秒超时
- 排名规则：准确率降序、用时升序
- 自动清理：已完成房间保留5分钟

### 6.4 排行榜模块

#### 功能描述
展示今日和本周的打字速度排名。

#### 排名类型
- 今日排名：按当日成绩排序
- 本周排名：按本周成绩排序
- 支持中英文分类排名
- 取前 50 名

### 6.5 听声打字模块

#### 功能描述
根据音频进行打字练习，支持多种语速。

#### 语速选项
- normal - 正常语速
- fast - 快速
- very-fast - 极快

#### 素材管理
- 内置素材列表（materials.json）
- 支持自定义素材创建
- 支持素材删除
- 音频文件存储在 audio/ 目录

---

## 7. AI 功能模块

### 7.1 架构设计

AI 功能采用前后端分离设计，所有 AI 调用通过后端代理，前端不直接调用模型。

```
前端 → 后端 API → AIClient → DeepSeek / Ollama
```

### 7.2 提示词模板系统

**文件路径**：[services/prompt_templates.py](file:///f:/wbe/DZ/backend/services/prompt_templates.py)

#### 设计原则
1. 明确角色：系统提示词设定为专业打字教练
2. 数据驱动：将数值转换为自然语言描述
3. 输出约束：强制要求返回合法 JSON
4. 类型差异化：针对不同练习类型提供专项分析指令

#### 练习类型
支持 5 种练习类型的定制化提示词：

| 类型 | 标识 | 分析重点 |
|------|------|----------|
| 通用打字 | general | 综合评估速度与准确率平衡 |
| 拼音输入 | pinyin | 声母韵母声调、平翘舌、前后鼻音 |
| 标点符号 | punctuation | 标点正确率、全角半角混淆 |
| 长句输入 | long_sentence | 耐力稳定性、速度衰减、长句错误集中区 |
| 英文技术 | english_tech | 专业术语拼写、大小写、格式规范 |

#### 核心函数

| 函数 | 说明 |
|------|------|
| `build_analysis_prompt(stats, practice_type)` | 构建打字分析提示词 |
| `build_exercise_prompt(mistakes, practice_type, test_type, word_count)` | 构建练习生成提示词 |
| `_get_analysis_system_prompt(practice_type)` | 获取分析系统提示词 |
| `_build_analysis_user_prompt(stats, practice_type)` | 构建分析用户提示词 |
| `_get_exercise_system_prompt(practice_type)` | 获取练习生成系统提示词 |
| `_build_exercise_user_prompt(...)` | 构建练习生成用户提示词 |

### 7.3 AI 功能列表

| 功能 | 接口 | 说明 |
|------|------|------|
| 打字分析 | POST /api/ai/analyze-typing | 分析打字数据，生成专业报告 |
| 针对性练习生成 | POST /api/ai/generate-exercise-from-mistakes | 根据错误字符生成练习文章 |
| 文本生成 | POST /api/ai/generate-text | 生成指定类型和难度的练习文本 |
| 错字练习生成 | POST /api/ai/generate-mistake-exercise | 生成错字练习文本 |
| 难度评估 | POST /api/ai/rate-difficulty | 评估文本的打字难度等级 |
| 打字提示 | GET /api/ai/hint | 提供字词的打字练习提示 |
| 诊断报告 | POST /api/ai/diagnosis | 生成全面的打字水平诊断 |
| 用户对比 | POST /api/ai/compare | 与全网用户水平对比 |
| 文本改写 | POST /api/ai/rewrite | 改写文本风格 |
| 连接测试 | POST /api/ai/test-connection | 测试 AI 连接是否正常 |

### 7.4 AI 配置

**存储位置**：前端 localStorage，键名 `aiSettings`

**配置字段**：

| 字段 | 类型 | 说明 |
|------|------|------|
| provider | string | AI 提供商（deepseek/ollama） |
| api_key | string | API 密钥 |
| base_url | string | API 基础 URL |
| model | string | 模型名称 |

### 7.5 打字分析响应格式

```json
{
  "summary": "总体评价（30字内）",
  "strengths": ["优势1", "优势2"],
  "weaknesses": ["不足1", "不足2"],
  "suggestions": ["建议1", "建议2", "建议3"],
  "detailed_report": "详细报告（可选）"
}
```

---

## 8. API 接口文档

### 8.1 接口总览

| 模块 | 前缀 | 接口数 |
|------|------|--------|
| 文章管理 | /api/articles | 3 |
| 打字成绩 | /api/typing | 6 |
| AI 功能 | /api/ai | 11 |
| 竞赛管理 | /api/competitions | - |
| 拼音练习 | /api/pinyin-practice | 4 |
| 听声打字 | /api/listening-typing | 5 |

### 8.2 文章相关接口

#### 获取文章列表
- **GET** `/api/articles`
- **查询参数**：lang, difficulty, page, page_size
- **响应**：分页文章列表

#### 获取文章详情
- **GET** `/api/articles/{article_id}`
- **响应**：文章详情

#### 创建文章
- **POST** `/api/articles`
- **请求体**：ArticleCreate
- **响应**：创建的文章详情

### 8.3 打字相关接口

#### 提交成绩
- **POST** `/api/typing/submit`
- **请求体**：
  ```json
  {
    "article_id": 1,
    "test_type": "cn",
    "duration": 60,
    "wpm": 50,
    "accuracy": 95.5,
    "error_chars": [{"char": "的", "count": 3}],
    "typed_text": "..."
  }
  ```

#### 获取今日排行榜
- **GET** `/api/typing/rankings/today?lang=cn`

#### 获取本周排行榜
- **GET** `/api/typing/rankings/week?lang=cn`

#### 获取用户成绩列表
- **GET** `/api/typing/scores/user/{user_id}`

#### 获取用户错误统计
- **GET** `/api/typing/mistakes`

### 8.4 AI 相关接口

#### 分析打字数据
- **POST** `/api/ai/analyze-typing`
- **请求体**：
  ```json
  {
    "accuracy": 95.5,
    "wpm": 50,
    "duration": 60,
    "total_chars": 100,
    "correct_chars": 95,
    "error_count": 5,
    "error_chars": [{"char": "的", "count": 3}],
    "test_type": "cn",
    "ai_config": {
      "provider": "ollama",
      "api_key": "",
      "base_url": "http://localhost:11434/",
      "model": "qwen2.5:7b-instruct"
    },
    "article_id": 1,
    "practice_type": "general"
  }
  ```
- **响应**：
  ```json
  {
    "summary": "总体评价",
    "strengths": ["优势1", "优势2"],
    "weaknesses": ["不足1", "不足2"],
    "suggestions": ["建议1", "建议2", "建议3"],
    "detailed_report": "详细报告"
  }
  ```

#### 根据错误生成练习
- **POST** `/api/ai/generate-exercise-from-mistakes`
- **请求体**：mistakes, test_type, word_count, ai_config, practice_type
- **响应**：generated_text

#### 测试 AI 连接
- **POST** `/api/ai/test-connection`
- **请求体**：ai_config
- **响应**：status, message

### 8.5 拼音练习接口

#### 获取练习阶段列表
- **GET** `/api/pinyin-practice/stages`

#### 获取指定阶段练习题
- **GET** `/api/pinyin-practice/exercises?stage=basic_syllable`

#### 创建自定义练习
- **POST** `/api/pinyin-practice/exercises/custom`
- **请求体**：`{ "text": "自定义文本" }`

#### 获取音节同音字
- **GET** `/api/pinyin-practice/valid_chars/{syllable}`

### 8.6 听声打字接口

#### 获取素材列表
- **GET** `/api/listening-typing/materials?speed=normal`

#### 获取单个素材
- **GET** `/api/listening-typing/materials/{id}?speed=normal`

#### 获取音频文件
- **GET** `/api/listening-typing/audio/{material_id}/{speed}`

#### 创建素材
- **POST** `/api/listening-typing/materials`
- **请求体**：title, text, difficulty

#### 删除素材
- **DELETE** `/api/listening-typing/materials/{material_id}`

---

## 9. 部署与运维

### 9.1 本地零配置启动（推荐，开源场景）

得益于 SQLite 文件型数据库，项目可在本地零配置启动，无需安装 MySQL / Redis 等外部服务。

#### 后端启动

```bash
# 1. 进入后端目录
cd backend

# 2. （可选）创建并激活虚拟环境
python -m venv venv
.\venv\Scripts\activate       # Windows
# source venv/bin/activate    # macOS / Linux

# 3. 安装依赖
pip install -r requirements.txt

# 4. 初始化数据库（建表 + 导入种子数据）
python scripts/init_db.py
# 可选参数：
#   --reset      删除并重建数据库
#   --seed-only  仅导入种子数据（表结构已存在）

# 5. 启动后端服务
python main.py
# 默认监听 http://localhost:8000
```

#### 前端启动

```bash
# 1. 进入前端目录
cd frontend

# 2. 安装依赖
npm install

# 3. 启动开发服务器
npm run dev
# 默认监听 http://localhost:5173

# 4. 构建生产版本（可选）
npm run build
```

#### 服务访问地址

| 服务 | 地址 |
|------|------|
| 前端 | http://localhost:5173 |
| 后端 API | http://localhost:8000 |
| API 文档（Swagger） | http://localhost:8000/docs |
| WebSocket 竞赛 | ws://localhost:8000/ws/race/{client_id} |

### 9.2 数据库初始化脚本

**文件路径**：[scripts/init_db.py](file:///f:/wbe/DZ/backend/scripts/init_db.py)

开源项目一键初始化数据库的入口脚本，封装了建表与种子数据导入。

| 命令 | 作用 |
|------|------|
| `python scripts/init_db.py` | 初始化数据库（若已存在则跳过建表） |
| `python scripts/init_db.py --reset` | 删除现有数据库文件并重建 |
| `python scripts/init_db.py --seed-only` | 仅导入种子数据（表结构已存在时使用） |

**核心流程**：
1. 调用 `_ensure_db_dir()` 创建 `data/` 目录
2. 通过 `Base.metadata.create_all` 创建所有表
3. 读取 [seed_data.sql](file:///f:/wbe/DZ/backend/seed_data.sql)，移除 `--` 注释行后按分号分割逐条执行
4. 导入过程自动启用 `PRAGMA foreign_keys=ON`

### 9.3 环境变量说明

#### 后端环境变量 (.env)

数据库默认零配置，以下变量均为可选：

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| SQLITE_DB_PATH | SQLite 数据库文件路径 | data/kukutype.db |
| REDIS_URL | Redis 连接地址（可选） | redis://localhost:6379/0 |
| DEEPSEEK_API_KEY | DeepSeek API 密钥 | - |
| DEEPSEEK_API_URL | DeepSeek API 地址 | https://api.deepseek.com/v1/chat/completions |
| ALIBABA_TTS_ACCESS_KEY | 阿里云 TTS AccessKey | - |
| ALIBABA_TTS_SECRET_KEY | 阿里云 TTS SecretKey | - |
| WECHAT_APP_ID | 微信 AppID | - |
| WECHAT_APP_SECRET | 微信 AppSecret | - |

> 参考 [backend/.env.example](file:///f:/wbe/DZ/backend/.env.example)

### 9.4 数据持久化

| 数据 | 存储位置 | 说明 |
|------|----------|------|
| 业务数据 | `data/kukutype.db` | SQLite 文件，首次运行自动创建 |
| 听声打字音频 | `backend/audio/` | TTS 生成的音频文件 |
| 拼音/听声素材 | `backend/exercises.json` / `materials.json` | 静态素材数据 |
| 自定义练习 | 浏览器 localStorage | 前端本地存储，不与后端同步 |
| 竞赛房间状态 | 后端内存 | 服务重启后丢失（设计如此） |

### 9.5 Docker Compose 一键部署

项目提供完整的 Docker Compose 部署方案，包含后端、前端、Nginx 反向代理、Redis 缓存四个服务，SQLite 数据库通过 volume 挂载持久化。

#### 服务列表

| 服务 | 镜像来源 | 端口 | 说明 |
|------|----------|------|------|
| backend | 构建自 ./backend | 8000 | FastAPI 后端（启动时自动初始化数据库） |
| frontend | 构建自 ./frontend | 5173 | Vue 前端（Nginx 托管静态资源） |
| nginx | nginx:alpine | 80 | Nginx 反向代理，统一入口 |
| redis | redis:7-alpine | - | Redis 缓存（可选依赖） |

#### 快速启动

```bash
# 1. 克隆项目到本地
git clone <repository-url>
cd DZ

# 2. 启动所有服务（首次会自动构建镜像）
docker compose up -d

# 3. 查看服务状态
docker compose ps

# 4. 查看日志
docker compose logs -f backend

# 5. 停止服务
docker compose down

# 6. 停止并删除数据卷（清空数据库和缓存）
docker compose down -v
```

#### 访问地址

| 服务 | 地址 |
|------|------|
| 统一入口（Nginx 代理） | http://localhost |
| 前端（直接访问） | http://localhost:5173 |
| 后端 API（直接访问） | http://localhost:8000 |
| API 文档（Swagger） | http://localhost:8000/docs |

#### 数据持久化

| 数据 | 挂载方式 | 宿主机路径 |
|------|----------|------------|
| SQLite 数据库 | bind mount | `./data/` |
| 听声打字音频 | bind mount | `./backend/audio/` |
| Redis 数据 | named volume | `redis_data`（Docker 内部管理） |

#### 配置说明

- **数据库**：SQLite 文件存储在 `./data/kukutype.db`，后端容器启动时自动执行 `scripts/init_db.py` 初始化
- **环境变量**：可通过 `docker-compose.yml` 的 `environment` 字段配置，或创建 `.env` 文件
- **Nginx 反向代理**：统一 80 端口，`/api/` 代理到后端，`/ws/` 代理 WebSocket，其余走前端
- **前端构建**：多阶段构建，Node.js 构建生产包，Nginx 托管静态资源，支持 SPA 路由 history 模式

---

## 10. 开发规范

### 10.1 后端开发规范

#### 项目结构
- 路由层：routers/ - 处理 HTTP 请求和响应
- 服务层：services/ - 业务逻辑实现
- 模型层：models/ - SQLAlchemy ORM 模型
- 模式层：schemas/ - Pydantic 数据验证模式
- 核心模块：core/ - 配置、数据库连接

#### 数据库
- ORM：SQLAlchemy 2.0 异步模式
- 迁移工具：Alembic（`render_as_batch=True`，兼容 SQLite）
- 数据库驱动：aiosqlite（异步）
- 数据库：SQLite 3（文件型，WAL 模式 + 外键约束）

#### 认证模式
- 当前采用游客模式，自动创建访客用户
- 无登录认证模块（已移除）
- 用户角色：guest / registered / vip

#### WebSocket 通信
- 使用 FastAPI 原生 WebSocket 支持
- 消息格式：JSON（event + data）
- 支持断线重连（30秒超时）

#### 代码规范
- 所有函数必须包含函数级注释
- 类型注解完整
- 异步函数使用 async/await

### 10.2 前端开发规范

#### API 调用规范
- 所有 API 请求通过 [api/index.js](file:///f:/wbe/DZ/frontend/src/api/index.js) 封装
- baseURL 统一为 `/api`（开发环境通过 Vite 代理转发）
- 超时时间：120 秒
- 响应自动解包（`response.data`）

#### 本地存储规范
| 键名 | 用途 |
|------|------|
| pinyin_custom_exercises | 自定义拼音练习 |
| typing_custom_articles | 自定义文章 |
| aiSettings | AI 设置 |

#### 样式规范
- UI 框架：Element Plus
- CSS 预处理器：Sass/SCSS
- 设计风格：极简现代、大量留白、克制用色
- 主色调：蓝色系（#3B82F6）
- 背景色：浅灰（#F9FAFB）
- 设计原则：less is more

#### 内容安全
- 使用 [sanitize.js](file:///f:/wbe/DZ/frontend/src/utils/sanitize.js) 进行内容过滤
- 功能：HTML 标签移除、XSS 防护、控制字符移除、空白规范化、长度限制

#### 组件规范
- 使用 Composition API + `<script setup>`
- Props 和 Emits 明确定义
- 组件内函数添加注释
- onUnmounted 清理定时器和事件监听器

---

## 11. 关键文件索引

### 11.1 后端入口与配置

| 文件 | 路径 | 说明 |
|------|------|------|
| main.py | [main.py](file:///f:/wbe/DZ/backend/main.py) | FastAPI 应用入口 |
| config.py | [config.py](file:///f:/wbe/DZ/backend/core/config.py) | 配置管理 |
| database.py | [database.py](file:///f:/wbe/DZ/backend/core/database.py) | 数据库连接 |

### 11.2 后端数据模型

| 文件 | 路径 | 说明 |
|------|------|------|
| user.py | [user.py](file:///f:/wbe/DZ/backend/models/user.py) | 用户模型 |
| article.py | [article.py](file:///f:/wbe/DZ/backend/models/article.py) | 文章模型 |
| score.py | [score.py](file:///f:/wbe/DZ/backend/models/score.py) | 成绩模型 |
| competition.py | [competition.py](file:///f:/wbe/DZ/backend/models/competition.py) | 竞赛模型 |

### 11.3 后端服务层

| 文件 | 路径 | 说明 |
|------|------|------|
| ai_client.py | [ai_client.py](file:///f:/wbe/DZ/backend/services/ai_client.py) | AI 客户端 |
| race_service.py | [race_service.py](file:///f:/wbe/DZ/backend/services/race_service.py) | 竞赛服务 |
| prompt_templates.py | [prompt_templates.py](file:///f:/wbe/DZ/backend/services/prompt_templates.py) | 提示词模板库 |
| article_service.py | [article_service.py](file:///f:/wbe/DZ/backend/services/article_service.py) | 文章服务 |
| score_service.py | [score_service.py](file:///f:/wbe/DZ/backend/services/score_service.py) | 成绩服务 |
| auth_service.py | [auth_service.py](file:///f:/wbe/DZ/backend/services/auth_service.py) | 认证服务 |

### 11.4 前端入口与配置

| 文件 | 路径 | 说明 |
|------|------|------|
| main.js | [main.js](file:///f:/wbe/DZ/frontend/src/main.js) | Vue 应用入口 |
| App.vue | [App.vue](file:///f:/wbe/DZ/frontend/src/App.vue) | 根组件 |
| router/index.js | [index.js](file:///f:/wbe/DZ/frontend/src/router/index.js) | 路由配置 |
| api/index.js | [index.js](file:///f:/wbe/DZ/frontend/src/api/index.js) | API 接口封装 |
| vite.config.js | [vite.config.js](file:///f:/wbe/DZ/frontend/vite.config.js) | Vite 配置 |

### 11.5 前端核心组件

| 文件 | 路径 | 说明 |
|------|------|------|
| TypingPractice.vue | [TypingPractice.vue](file:///f:/wbe/DZ/frontend/src/components/TypingPractice.vue) | 打字练习组件 |
| ResultModal.vue | [ResultModal.vue](file:///f:/wbe/DZ/frontend/src/components/ResultModal.vue) | 结果弹窗组件 |
| NavBar.vue | [NavBar.vue](file:///f:/wbe/DZ/frontend/src/layouts/NavBar.vue) | 导航栏组件（位于 layouts 目录） |

### 11.6 前端工具与状态

| 文件 | 路径 | 说明 |
|------|------|------|
| typing.js | [typing.js](file:///f:/wbe/DZ/frontend/src/stores/typing.js) | 打字状态管理 |
| useStorage.js | [composables/storage/useStorage.js](file:///f:/wbe/DZ/frontend/src/composables/storage/useStorage.js) | 本地存储与提示 |
| useRaceWebSocket.js | [composables/websocket/useRaceWebSocket.js](file:///f:/wbe/DZ/frontend/src/composables/websocket/useRaceWebSocket.js) | 竞赛 WebSocket |
| sanitize.js | [sanitize.js](file:///f:/wbe/DZ/frontend/src/utils/sanitize.js) | 内容安全过滤 |

### 11.7 脚本与部署配置

| 文件 | 路径 | 说明 |
|------|------|------|
| init_db.py | [backend/scripts/init_db.py](file:///f:/wbe/DZ/backend/scripts/init_db.py) | 数据库初始化脚本（建表 + 种子数据） |
| seed_data.sql | [backend/seed_data.sql](file:///f:/wbe/DZ/backend/seed_data.sql) | SQLite 种子数据 |
| .env.example | [backend/.env.example](file:///f:/wbe/DZ/backend/.env.example) | 环境变量示例 |
| Dockerfile（后端） | [backend/Dockerfile](file:///f:/wbe/DZ/backend/Dockerfile) | 后端容器镜像构建 |
| Dockerfile（前端） | [frontend/Dockerfile](file:///f:/wbe/DZ/frontend/Dockerfile) | 前端多阶段构建镜像 |
| nginx.conf（前端） | [frontend/nginx.conf](file:///f:/wbe/DZ/frontend/nginx.conf) | 前端静态资源 Nginx 配置 |
| default.conf（网关） | [nginx/default.conf](file:///f:/wbe/DZ/nginx/default.conf) | Nginx 反向代理配置 |
| docker-compose.yml | [docker-compose.yml](file:///f:/wbe/DZ/docker-compose.yml) | Docker Compose 一键编排 |
| 0001_initial.py | [backend/alembic/versions/0001_initial.py](file:///f:/wbe/DZ/backend/alembic/versions/0001_initial.py) | 初始数据库迁移 |
| 0002_add_practice_type.py | [backend/alembic/versions/0002_add_practice_type.py](file:///f:/wbe/DZ/backend/alembic/versions/0002_add_practice_type.py) | practice_type 字段迁移 |
| 0003_add_daily_challenges.py | [backend/alembic/versions/0003_add_daily_challenges.py](file:///f:/wbe/DZ/backend/alembic/versions/0003_add_daily_challenges.py) | 新增 daily_challenges 表 |

---

## 附录

### A. 项目版本信息

- 版本号：2.1.0
- 状态：已开源（GitHub）
- 文档生成时间：2026-07-03
- 项目路径：f:\wbe\DZ
- 文档版本：2.1.0

### B. 版本演进说明

| 版本 | 时间 | 主要变更 |
|------|------|----------|
| 1.0.0 | 2026-06-25 | 初始版本，基于 MySQL 8.0 |
| 2.0.0 | 2026-07-03 | 数据库迁移至 SQLite（零配置部署）；修复成绩提交 422 错误；新增每日挑战表；项目清理并开源 |

### C. 注意事项

1. 登录认证模块已移除，当前使用游客模式
2. AI 功能需要配置 API Key 或本地 Ollama 服务
3. 自定义练习数据存储在前端 localStorage，不与后端同步
4. 实时竞赛房间数据存储在内存中，服务重启后丢失
5. 听声打字素材存储在 JSON 文件中，非数据库持久化
6. 前端 axios 超时设置为 120 秒，后端 Ollama 调用超时设置为 1200 秒
7. 所有 AI 调用必须通过后端，前端不直接调用模型
8. 数据库为 SQLite 文件型，首次运行 `scripts/init_db.py` 自动创建，无需安装任何数据库服务
9. 成绩提交接口在 `schemas/score.py` 中通过 `field_validator` 做了数据清洗，兼容前端各类脏数据，避免 422 错误

---

*文档版本：2.0.0*
*最后更新：2026-07-03*
