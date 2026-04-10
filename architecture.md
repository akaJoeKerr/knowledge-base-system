# 定向分类 + 关键字向量检索 本地知识库系统

## 1. 系统架构图

```
┌─────────────────────────────────────────────────────────────────────────┐
│                           用户交互层 (User Layer)                         │
│                        FastAPI + WebSocket (实时对话)                     │
└─────────────────────────────────────────────────────────────────────────┘
                                        │
                                        ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                           Agent 智能路由层 (Agent Layer)                    │
│  ┌──────────────┐         ┌──────────────┐         ┌──────────────┐        │
│  │ 分类Agent     │────▶    │ 关键字Agent    │────▶    │ 相似度Agent     │        │
│  │ (方向选择)     │         │ (正则匹配)     │         │ (向量相似度)     │        │
│  └──────────────┘         └──────────────┘         └──────────────┘        │
└─────────────────────────────────────────────────────────────────────────┘
                                        │
                                        ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                          检索层 (Retrieval Layer)                         │
│  ┌──────────────────────────────┐    ┌──────────────────────────────┐    │
│  │   方向索引库 (Redis/SQLite)    │    │   Chroma 向量数据库         │    │
│  │   Category │ Keyword List     │    │   Document │ Vector │ Meta  │    │
│  └──────────────────────────────┘    └──────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────────────┘
                                        │
                                        ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                         存储层 (Storage Layer)                            │
│  ┌──────────────────┐    ┌──────────────────┐    ┌──────────────────┐   │
│  │  原始文件存储         │    │  总结提炼数据库      │    │  分类方向库        │   │
│  │  /data/docs/*      │    │  (SQLite/PG)     │    │  (JSON/SQlite)   │   │
│  └──────────────────┘    └──────────────────┘    └──────────────────┘   │
└─────────────────────────────────────────────────────────────────────────┘
                                        │
                                        ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                       数据采集层 (Ingestion Layer)                        │
│  ┌──────────┐       ┌──────────┐       ┌──────────┐       ┌──────────┐   │
│  │文件监控  │──────▶│大模型总结 │──────▶│自动分类  │──────▶│关键字提取 │   │
│  │(Watchdog)│       │(LLM API) │       │(LLM/规则)│       │(LLM/正则)│   │
│  └──────────┘       └──────────┘       └──────────┘       └──────────┘   │
└─────────────────────────────────────────────────────────────────────────┘
                                        │
                                        ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                         源数据层 (Source Layer)                           │
│                    /知识库文件/ {pdf,md,txt,docx...}                      │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 2. 核心数据流图

```
                        ┌─────────────────┐
                        │  文件夹变更事件   │
                        │ (新增/修改)      │
                        └────────┬────────┘
                                 │
                                 ▼
                        ┌─────────────────┐
                        │  1. 文件内容解析   │
                        │    - PDF读取     │
                        │    - Markdown   │
                        │    - Word/Docx  │
                        └────────┬────────┘
                                 │
                                 ▼
                        ┌─────────────────┐
                        │  2. LLM 总结提炼  │
                        │   输入: 原文内容   │
                        │   输出: 摘要文本   │
                        └────────┬────────┘
                                 │
                                 ▼
                        ┌─────────────────┐
                        │  3. 保存到数据库  │
                        │   - 原始文件路径   │
                        │   - 摘要内容      │
                        └────────┬────────┘
                                 │
                                 ▼
                        ┌─────────────────┐
                        │  4. LLM 自动分类   │
                        │   输入: 摘要内容   │
                        │   输出: 分类方向   │
                        └────────┬────────┘
                                 │
                                 ▼
                        ┌─────────────────┐
                        │  5. 关键字提取     │
                        │   从分类方向中     │
                        │   提取关键字列表   │
                        └────────┬────────┘
                                 │
                                 ▼
                        ┌─────────────────┐
                        │  6. 向量化嵌入     │
                        │   摘要 → Vector   │
                        └────────┬────────┘
                                 │
                                 ▼
                        ┌─────────────────┐
                        │  7. 存入检索引擎   │
                        │   - 方向索引库     │
                        │   - Chroma向量库  │
                        └─────────────────┘

                    === 查询流程 ===

                        ┌─────────────────┐
                        │  用户查询/对话    │
                        └────────┬────────┘
                                 │
                                 ▼
                        ┌─────────────────┐
                        │  Agent:分类选择   │
                        │   查语意 → 方向   │
                        └────────┬────────┘
                                 │
                                 ▼
                        ┌─────────────────┐
                        │  Agent:关键字匹配 │
                        │   正则匹配关键字  │
                        └────────┬────────┘
                                 │
                                 ▼
                        ┌─────────────────┐
                        │  获取候选摘要集合  │
                        └────────┬────────┘
                                 │
                                 ▼
                        ┌─────────────────┐
                        │  Agent:相似度计算 │
                        │   查向量相似度    │
                        └────────┬────────┘
                                 │
                                 ▼
                        ┌─────────────────┐
                        │  返回相关内容      │
                        │   + 原始文件引用   │
                        └─────────────────┘
```

---

## 3. 模块设计

### 3.1 数据采集模块 (Ingestion Module)

| 子模块 | 功能 | 技术栈 |
|-------|------|--------|
| **文件监控** | 监听指定文件夹文件变化 (创建/修改/删除) | `watchdog` |
| **内容解析器** | 解析 PDF/Markdown/TXT/Word/HTML | `PyPDF2`/`python-docx`/`BeautifulSoup` |
| **LLM 提炼器** | 调用大模型对原文进行总结提炼 | `LangChain` + LLM API |
| **自动分类器** | 基于摘要内容自动分类 | `LangChain` + 分类 Prompt |
| **关键字提取器** | 从分类/摘要中提取关键字 | `LangChain` / 正则规则 |
| **向量化器** | 将摘要文本转为向量 | LangChain Embeddings + Chroma |

---

### 3.2 检索模块 (Retrieval Module)

| 子模块 | 功能 | 技术栈 |
|-------|------|--------|
| **分类路由 Agent** | 分析用户查询，映射到分类方向 | LangChain Agent / Router |
| **关键字匹配 Agent** | 使用正则匹配分类方向下的关键字 | Python `re` / FuzzyWuzzy |
| **相似度计算 Agent** | 计算查询与摘要的向量相似度 | Chroma `similarity_search` |
| **结果排序器** | 综合得分排序返回结果 | 自定义评分算法 |

---

### 3.3 存储模块 (Storage Module)

| 存储 | 用途 | 技术栈 |
|-----|------|--------|
| **SQLite** | 元数据、分类方向、关键字配置 | `sqlite3` |
| **Chroma** | 向量数据库，存储摘要向量 | `chromadb` |
| **Redis** (可选) | 缓存热门查询结果 | `redis` |
| **文件系统** | 原始文档存储 | 本地目录 |

---

### 3.4 API 服务模块 (API Module)

| 端点 | 功能 |
|-----|------|
| `POST /api/chat` | 用户对话接口 |
| `POST /api/ingest` | 手动触发文件采集 |
| `POST /api/documents/add` | 添加单个文档 |
| `GET /api/categories` | 获取所有分类方向 |
| `GET /api/search` | 直接检索接口 |
| `GET /api/health` | 健康检查 |

---

### 3.5 配置模块 (Config Module)

| 配置项 | 说明 |
|-------|------|
| `SOURCE_DIR` | 源文件目录 |
| `WATCH_INTERVAL` | 文件监听轮询间隔 |
| `LLM_API_KEY` | LLM API 密钥 |
| `LLM_MODEL` | 使用的模型 |
| `EMBEDDING_MODEL` | 向量嵌入模型 |
| `CHROMA_PERSIST_DIR` | Chroma 持久化目录 |
| `DB_PATH` | SQLite 数据库路径 |

---

## 4. 数据库设计

### 4.1 SQLite 表结构

```sql
-- 原始文档表
CREATE TABLE documents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    file_path TEXT UNIQUE NOT NULL,           -- 文件路径
    file_name TEXT NOT NULL,                  -- 文件名
    file_type TEXT,                           -- 文件类型
    file_size INTEGER,                        -- 文件大小
    content TEXT,                             -- 原文内容 (可选)
    summary TEXT NOT NULL,                    -- LLM 摘要
    category_id INTEGER,                      -- 所属分类
    keywords TEXT,                            -- 关键字 (JSON数组)
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (category_id) REFERENCES categories(id)
);

-- 分类方向表
CREATE TABLE categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,                -- 分类名称
    description TEXT,                         -- 分类描述
    keywords TEXT NOT NULL,                   -- 分类关键字 (JSON数组)
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 关键字索引表 (优化正则匹配性能)
CREATE TABLE category_keywords (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    category_id INTEGER,                      -- 所属分类
    keyword TEXT NOT NULL,                    -- 关键字
    regex_pattern TEXT,                       -- 正则模式
    priority INTEGER DEFAULT 0,               -- 优先级
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (category_id) REFERENCES categories(id)
);

-- 文件监控日志表
CREATE TABLE ingestion_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    file_path TEXT NOT NULL,
    event_type TEXT NOT NULL,                 -- created/modified/deleted
    status TEXT,                              -- success/failed
    error_message TEXT,
    processed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 4.2 Chroma Collection Schema

```python
{
    "collection_name": "summaries",

    "documents": [               # 摘要文本
        "这篇文档讲述了..."
    ],

    "embeddings": [...],         # 向量维度取决于 embedding 模型

    "metadatas": [
        {
            "doc_id": 1,         # 对应 documents.id
            "category_id": 2,    # 所属分类
            "file_path": "...",  # 原始文件路径
            "file_type": "pdf"
        }
    ]
}
```

---

## 5. 核心工作流程

### 5.1 文件采集流程

```python
1. Watchdog 监听 SOURCE_DIR 目录
2. 检测到文件变更事件
3. 根据 file_type 选择对应的解析器
4. 提取文本内容
5. 调用 LLM 生成摘要
6. 调用 LLM 进行分类 (返回 category_id)
7. 提取/生成关键字
8. 将摘要向量化
9. 存储：
   - SQLite: documents 表
   - Chroma: 摘要向量 + 元数据
   - category_keywords: 关键字索引
10. 记录 ingestion_log
```

### 5.2 智能检索流程

```python
输入: 用户查询文本 Q

1. 分类 Agent:
   - 将 Q 与各个分类描述对比
   - 选择最匹配的分类 direction

2. 关键字 Agent:
   - 获取 direction 下的关键字列表
   - 对 Q 进行正则匹配
   - 返回匹配到的关键字集合 K

3. 相似度 Agent:
   - 从 SQLite 查询包含 K 的文档摘要集合 D
   - 将 Q 向量化 query_vector
   - 对 D 中每个摘要计算相似度
   - 取 Top-N 结果

4. 返回:
   - 摘要内容
   - 相似度得分
   - 原始文件路径引用
```

---

## 6. 技术依赖

```txt
fastapi==0.109.0              # Web 框架
uvicorn==0.27.0               # ASGI 服务器
langchain==0.1.0              # LLM 编排
langchain-openai==0.0.2       # OpenAI 集成
chromadb==0.4.22              # 向量数据库
watchdog==3.0.0               # 文件监控
PyPDF2==3.0.1                 # PDF 解析
python-docx==1.1.0            # Word 解析
beautifulsoup4==4.12.3        # HTML 解析
openai==1.10.0                # OpenAI API (或其他 LLM)
tiktoken==0.5.2               # Token 计数
python-dotenv==1.0.0          # 环境变量
```

---

## 7. 目录结构

```
knowledge-base/
├── config/                   # 配置文件
│   ├── settings.yaml         # 主配置
│   └── prompts/              # LLM Prompt 模板
│       ├── summary.md
│       ├── classify.md
│       └── extract_keywords.md
├── data/                     # 数据目录
│   ├── docs/                 # 原始文档存储
│   ├── db/                   # SQLite 数据库
│   └── chroma/               # Chroma 持久化目录
├── src/
│   ├── api/                  # FastAPI 路由
│   │   └── main.py
│   ├── agents/               # Agent 实现
│   │   ├── category_agent.py
│   │   ├── keyword_agent.py
│   │   └── similarity_agent.py
│   ├── ingestion/            # 数据采集
│   │   ├── file_watcher.py
│   │   ├── parsers/
│   │   │   ├── pdf_parser.py
│   │   │   ├── md_parser.py
│   │   │   └── docx_parser.py
│   │   └── llm_processor.py
│   ├── storage/              # 存储层
│   │   ├── db_manager.py
│   │   └── vector_store.py
│   └── utils/                # 工具函数
│       ├── logger.py
│       └── config_loader.py
├── tests/                    # 测试
├── requirements.txt
└── README.md
```

---

## 8. 关键设计决策

| 决策点 | 方案选择 | 原因 |
|-------|---------|------|
| 向量数据库 | Chroma | 轻量级、Python原生、本地持久化友好 |
| LLM 选型 | 开放接口，默认 OpenAI | 灵活切换，可替换为本地模型/Ollama |
| 文件监控 | Watchdog | 跨平台，事件驱动，性能好 |
| 分类策略 | LLM 自动分类 + 人工修正 | 智能初始化，可随时调整 |
| 关键字匹配 | 正则 + 模糊匹配 | 速度快，可控性强 |
| 数据存储 | SQLite + Chroma | 零配置，本地文件系统即可 |

---

## 9. 下一步实施建议

| 阶段 | 任务 | 优先级 |
|-----|------|--------|
| P1 | 搭建 FastAPI 服务 + SQLite 初始化 | 🔴 高 |
| P1 | 实现文件监控 + 单类解析器 (PDF) | 🔴 高 |
| P2 | 集成 LLM 摘要 + 向量化 + Chroma | 🟡 中 |
| P2 | 实现分类 Agent + 相似度检索 | 🟡 中 |
| P3 | Web UI 前端界面 | 🟢 低 |
| P3 | 多文件类型支持 + 错误处理 | 🟢 低 |

---

**文档版本**: v1.0
**创建日期**: 2026-04-10
