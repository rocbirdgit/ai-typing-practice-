# 🚀 AI Typing Practice

<p align="center">
  <strong>AI 驱动的智能打字练习平台</strong>
</p>

<p align="center">
  <a href="#功能特性">✨ 功能特性</a> ·
  <a href="#技术栈">🛠️ 技术栈</a> ·
  <a href="#快速开始">⚡ 快速开始</a> ·
  <a href="#docker-部署">🐳 Docker 部署</a> ·
  <a href="#codespaces-一键开发">☁️ Codespaces</a> ·
  <a href="#项目结构">📂 项目结构</a> ·
  <a href="#许可证">📄 许可证</a>
</p>

---

## ✨ 功能特性

### 🎯 多模式打字练习
- **中文练习**：丰富的文章库，支持拼音标注
- **英文练习**：经典英文段落与文章
- **拼音练习**：从声母韵母到完整拼音，循序渐进
- **听声打字**：基于 TTS 的听打训练，提升听力与反应
- **五笔练习**：五笔字型输入法练习

### 🤖 AI 智能分析
- **五维能力雷达图**：速度、准确、节奏、稳定、持久全面评估
- **错误字符统计**：精准定位薄弱环节
- **个性化练习生成**：AI 根据弱点定制训练内容
- **智能建议**：针对性的提升建议

### 🏆 竞赛与排行榜
- **实时多人竞赛**：WebSocket 实时对战，和朋友一起练
- **排行榜系统**：今日/本周排名，激励持续进步
- **每日挑战**：每天一道挑战题，培养练习习惯

### 👥 零门槛使用
- **游客模式**：无需注册登录，打开即用
- **零配置部署**：SQLite 文件型数据库，无需安装数据库服务
- **响应式设计**：适配各种屏幕尺寸

---

## 🛠️ 技术栈

### 前端
- **框架**：Vue 3.4 + Vite 5
- **状态管理**：Pinia 2
- **UI 组件**：Element Plus 2
- **图表**：ECharts 5
- **路由**：Vue Router 4
- **HTTP 客户端**：Axios 1

### 后端
- **框架**：FastAPI 0.104+
- **异步服务器**：Uvicorn
- **ORM**：SQLAlchemy 2.0（异步模式）
- **数据库迁移**：Alembic
- **数据库**：SQLite 3（aiosqlite 异步驱动）
- **AI 接口**：DeepSeek / Ollama
- **语音合成**：edge-tts / 阿里云 TTS
- **拼音处理**：pypinyin

### 部署
- **容器化**：Docker + Docker Compose
- **反向代理**：Nginx
- **缓存**：Redis（可选）

---

## ⚡ 快速开始

### 环境要求
- Python 3.10+
- Node.js 18+
- npm 或 pnpm

### 后端启动

```bash
# 进入后端目录
cd backend

# （可选）创建虚拟环境
python -m venv venv
source venv/bin/activate   # Windows: .\venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 初始化数据库（建表 + 种子数据）
python scripts/init_db.py

# 启动服务
python main.py
```

后端服务运行在 http://localhost:8000  
API 文档（Swagger）：http://localhost:8000/docs

### 前端启动

```bash
# 进入前端目录
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

前端运行在 http://localhost:5173

---

## 🐳 Docker 部署

一行命令启动全部服务：

```bash
docker compose up -d
```

### 服务列表

| 服务 | 端口 | 说明 |
|------|------|------|
| Nginx 网关 | 80 | 统一入口，反向代理 |
| 前端 | 5173 | Vue 3 应用 |
| 后端 API | 8000 | FastAPI 服务 |
| Redis | - | 缓存服务（可选） |

### 访问地址

- **统一入口**：http://localhost
- **API 文档**：http://localhost:8000/docs

### 数据持久化

| 数据 | 宿主机路径 |
|------|------------|
| SQLite 数据库 | `./data/kukutype.db` |
| 听声打字音频 | `./backend/audio/` |

---

## ☁️ Codespaces 一键开发

点击 GitHub 仓库首页的 **Code → Codespaces → Create codespace on main**，即可在云端一键启动完整开发环境，无需本地安装任何依赖。

### 包含内容
- Python 3.11 + Node.js 18 + pnpm
- 自动安装 Python 依赖和 npm 依赖
- 自动初始化 SQLite 数据库
- 自动启动后端（8000端口）和前端（5173端口）
- 预配置 VS Code 扩展（Python、Volar、ESLint、Prettier、Docker 等）
- Redis 缓存服务

### 使用方式

1. 在 GitHub 仓库页面点击 **Code** 按钮
2. 切换到 **Codespaces** 选项卡
3. 点击 **Create codespace on main**
4. 等待环境构建完成（约 2-3 分钟）
5. 前后端自动启动，在弹出的端口面板中点击前端地址即可预览

---

## 📂 项目结构

```
ai-typing-practice/
├── .devcontainer/          # Dev Container 配置（GitHub Codespaces）
│   ├── devcontainer.json   # 主配置文件
│   ├── docker-compose.yml  # 开发环境编排
│   ├── Dockerfile          # 开发镜像构建
│   ├── post-create.sh      # 容器创建后执行（装依赖+初始化）
│   └── post-start.sh       # 容器启动后执行（启动前后端服务）
├── backend/                 # 后端服务（FastAPI）
│   ├── core/                # 核心配置
│   │   ├── config.py        # 配置管理
│   │   └── database.py      # 数据库连接
│   ├── models/              # SQLAlchemy 模型
│   ├── routers/             # API 路由
│   ├── schemas/             # Pydantic 数据模式
│   ├── services/            # 业务逻辑服务
│   ├── scripts/
│   │   └── init_db.py       # 数据库初始化脚本
│   ├── alembic/             # 数据库迁移
│   ├── main.py              # 应用入口
│   ├── seed_data.sql        # 种子数据
│   └── requirements.txt     # Python 依赖
├── frontend/                # 前端应用（Vue 3）
│   ├── src/
│   │   ├── api/             # API 接口
│   │   ├── components/      # 公共组件
│   │   ├── composables/     # 组合式函数
│   │   ├── layouts/         # 布局组件
│   │   ├── stores/          # Pinia 状态
│   │   ├── utils/           # 工具函数
│   │   ├── views/           # 页面视图
│   │   └── main.js          # 入口
│   └── package.json
├── nginx/                   # Nginx 反向代理配置
├── data/                    # SQLite 数据库（运行时生成）
├── docker-compose.yml       # Docker Compose 编排
├── CodeWiki.md              # 项目代码 Wiki
├── LICENSE                  # MIT 许可证
└── README.md
```

---

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

1. Fork 本仓库
2. 创建你的特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交你的改动 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启一个 Pull Request

---

## 📄 许可证

本项目基于 [MIT License](LICENSE) 开源。

---

<p align="center">
  Made with ❤️ by rocbirdgit
</p>
