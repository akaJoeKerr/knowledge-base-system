# OpenClaw Skill 集成

将知识库系统集成到 OpenClow Agent 中，实现智能文档检索能力。

---

## 📁 文件结构

```
openclaw/
└── skills/
    └── knowledge-base/
        └── SKILL.md          # OpenClow skill 定义
```

---

## 🚀 安装步骤

### 1. 复制 Skill 到 OpenClaw 工作区

```bash
# 创建 skills 目录（如果不存在）
mkdir -p ~/.openclaw/workspace/skills

# 复制 knowledge-base skill
cp -r openclaw/skills/knowledge-base ~/.openclaw/workspace/skills/
```

**Windows 用户**:
```powershell
# 使用 PowerShell
New-Item -ItemType Directory -Path "$env:USERPROFILE\.openclaw\workspace\skills" -Force
Copy-Item -Recurse -Force openclaw\skills\knowledge-base "$env:USERPROFILE\.openclaw\workspace\skills\"
```

### 2. 启动知识库 API 服务

```bash
cd backend
python -m venv venv
source venv/bin/activate           # Linux/Mac
# 或
venv\Scripts\activate              # Windows

pip install -r requirements.txt
python -m uvicorn src.main:app --host 0.0.0.0 --port 8000
```

### 3. 配置环境变量（可选）

在 OpenClaw 配置中设置 API 地址：

```bash
export KNOWLEDGE_BASE_URL="http://localhost:8000"
```

或在 `.openclaw/config.yaml` 中配置：
```yaml
config:
  knowledge_base_url: "http://localhost:8000"
```

### 4. 重启 OpenClow 加载 Skill

```bash
# 在 OpenClow 聊天中
/new

# 或重启网关
openclow gateway restart
```

### 5. 验证 Skill 已加载

```bash
openclow skills list
```

应该看到 `knowledge_base` 在列表中。

---

## 💡 使用方式

### 基本查询

在 OpenClow 聊天中直接提问：

```
用户: API 的限流策略是什么？
用户: 公司的请假制度有哪些规定？
用户: 产品需求收集的流程是怎样的？
```

### 指定分类

```
用户: 在技术文档中搜索关于数据库的内容
用户: 查找产品管理分类下的用户反馈处理方法
```

### 添加新文档

```
用户: 把这个文件添加到知识库：/path/to/document.pdf
```

---

## 🔧 Skill 能力

| 能力 | 说明 | curl 命令示例 |
|-----|------|--------------|
| 搜索文档 | 智能检索三阶段流程 | `POST /api/search` |
| 列出分类 | 查看所有分类方向 | `GET /api/categories` |
| 获取详情 | 获取完整文档信息 | `GET /api/documents/{id}` |
| 添加文档 | 将新文档加入知识库 | `POST /api/documents/add` |

---

## 📊 测试示例

```bash
openclow agent --message "搜索关于API限流的文档"
```

或直接在 OpenClow 聊天中回答相关问题。

---

## ⚙️ 配置项

在 SKILL.md 的 frontmatter 中定义的要求：

```yaml
metadata:
  openclaw:
    requires:
      bins:
        - python           # 需要 Python 运行时
      config:
        - knowledge_base_url   # API 端点配置
```

---

## 📝 工作流程示例

**用户输入**：`公司的加班制度是什么？`

**OpenClow 执行流程**：
1. 识别需要查询知识库
2. 调用搜索 API：`curl -X POST $KNOWLEDGE_BASE_URL/api/search -d '{"query":"加班制度"}'`
3. 解析返回结果
4. 提取相关信息
5. 组织回答并引用来源

---

## 🧪 测试清单

- [ ] Skill 正确加载到 OpenClow
- [ ] API 服务正常运行
- [ ] 简单搜索查询返回结果
- [ ] 不同分类可以正确识别
- [ ] 添加文档功能正常
- [ ] 环境变量正确配置

---

## 🐛 故障排除

### 问题：Skill 未加载

```bash
# 检查 skill 是否存在于工作区
ls ~/.openclaw/workspace/skills/knowledge-base/

# 重启 OpenClow
openclow gateway restart
```

### 问题：API 连接失败

```bash
# 检查服务是否运行
curl http://localhost:8000/api/health

# 检查环境变量
echo $KNOWLEDGE_BASE_URL
```

### 问题：搜索无结果

- 确认文档已添加到知识库
- 尝试不同搜索关键词
- 指定分类来扩大搜索范围

---

## 🔗 相关链接

- [OpenClow Skills 文档](https://docs.openclaw.ai/tools/creating-skills)
- [项目 README](../README.md)
- [API 文档](../README.md#api-文档)

---

**Skill 版本**: 1.0.0
**创建日期**: 2026-04-10
