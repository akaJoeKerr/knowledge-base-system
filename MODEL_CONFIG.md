# LLM 模型配置指南

本指南介绍如何配置知识库系统使用各种主流 LLM 服务。

## 📋 目录

- [快速开始](#快速开始)
- [OpenAI](#openai)
- [Azure OpenAI](#azure-openai)
- [Anthropic Claude](#anthropic-claude)
- [国内主流模型](#国内主流模型)
  - [DeepSeek](#deepseek)
  - [通义千问](#通义千问)
  - [Kimi / Moonshot AI](#kimi--moonshot-ai)
  - [智谱 ChatGLM](#智谱-chatglm)
  - [百度文心](#百度文心)
- [本地模型](#本地模型)
  - [Ollama](#ollama)
  - [vLLM](#vllm)
- [配置模板](#配置模板)

---

## 🔧 快速开始

### 1. 复制配置文件

```bash
cp backend/.env.example backend/.env
```

### 2. 选择你的模型配置

在 `backend/.env` 中设置：

```bash
 LLM_API_KEY=your_api_key_here
 LLM_MODEL=gpt-4                           # 改为你要使用的模型
 LLM_BASE_URL=https://api.openai.com/v1   # 改为模型的 API 地址
 EMBEDDING_MODEL=text-embedding-3-small
```

### 3. 重启服务

```bash
# 停止旧服务
# 启动新服务
python -m uvicorn src.main:app --host 0.0.0.0 --port 8000
```

---

## 🟢 OpenAI

### 标准配置

```bash
LLM_API_KEY=sk-xxxxx
LLM_MODEL=gpt-4
LLM_BASE_URL=https://api.openai.com/v1
EMBEDDING_MODEL=text-embedding-3-small
```

### 模型选项

**文本模型**：
- `gpt-4-turbo` - 最新 GPT-4 Turbo
- `gpt-4` - 标准 GPT-4
- `gpt-3.5-turbo` - 经济实惠

**Embedding 模型**：
- `text-embedding-3-large` - 更高精度
- `text-embedding-3-small` - 更快更省
- `text-embedding-ada-002` - 兼容旧版

---

## 🔵 Azure OpenAI

### 配置

```bash
LLM_API_KEY=your_azure_api_key
LLM_MODEL=gpt-4             # 你的部署名称
LLM_BASE_URL=https://your-resource.openai.azure.com/
EMBEDDING_MODEL=text-embedding-ada-002
```

### 注意

- `LLM_BASE_URL` 格式：`https://<your-resource-name>.openai.azure.com/`
- `LLM_MODEL` 填 Azure 部署名称，不是模型名称
- 在末尾添加 `/` 确保正确的端点格式

---

## 🟣 Anthropic Claude

### 配置（需要修改代码支持）

当前系统默认使用 OpenAI 格式。要使用 Claude，有两个选择：

#### 选项 1：使用兼容代理（推荐）

使用 OpenAI 格式的 Claude 代理：

```bash
LLM_API_KEY=your_anthropic_api_key
LLM_MODEL=claude-3-opus-20240229
LLM_BASE_URL=https://claude-opus.example.com/v1
```

#### 选项 2：直接集成

需要修改 `LLMProcessor` 使用 Anthropic SDK，配置如下：

```bash
LLM_API_KEY=sk-ant-xxxxx
LLM_MODEL=claude-3-opus-20240229
LLM_BASE_URL=https://api.anthropic.com
```

---

## 🇨🇳 国内主流模型

### DeepSeek

#### 配置

```bash
LLM_API_KEY=your_deepseek_api_key
LLM_MODEL=deepseek-chat
LLM_BASE_URL=https://api.deepseek.com
EMBEDDING_MODEL=deepseek-embedding
EMBEDDING_DIMENSIONS=1536
```

#### 模型选项

- `deepseek-chat` - 通用对话
- `deepseek-coder` - 代码专用

---

### 通义千问 (Alibaba)

#### 配置

```bash
LLM_API_KEY=your_dashscope_api_key
LLM_MODEL=qwen-turbo
LLM_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
EMBEDDING_MODEL=text-embedding-v2
EMBEDDING_DIMENSIONS=1536
```

#### 模型选项

- `qwen-turbo` - 快速响应
- `qwen-plus` - 性能更强
- `qwen-max` - 最强性能
- `qwen-max-longcontext` - 长上下文

---

### Kimi / Moonshot AI

#### 配置

```bash
LLM_API_KEY=your_moonshot_api_key
LLM_MODEL=moonshot-v1-8k
LLM_BASE_URL=https://api.moonshot.cn/v1
EMBEDDING_MODEL=embedding-v1
EMBEDDING_DIMENSIONS=1536
```

#### 模型选项

- `moonshot-v1-8k` - 8K 上下文
- `moonshot-v1-32k` - 32K 上下文
- `moonshot-v1-128k` - 128K 上下文

---

### 智谱 ChatGLM

#### 配置

```bash
LLM_API_KEY=your_zhipu_api_key
LLM_MODEL=glm-4
LLM_BASE_URL=https://open.bigmodel.cn/api/paas/v4
EMBEDDING_MODEL=embedding-2
EMBEDDING_DIMENSIONS=1024
```

#### 模型选项

- `glm-4` - 最新 GLM-4
- `glm-3-turbo` - GLM-3 Turbo
- `glm-4v` - 多模态版本

---

### 百度文心

#### 配置

```bash
LLM_API_KEY=your_baidu_api_key
LLM_MODEL=ERNIE-Bot-turbo
LLM_BASE_URL=https://aip.baidubce.com/rpc/2.0/ai_custom/v1/wenxinworkshop/chat
EMBEDDING_MODEL=embedding-v1
EMBEDDING_DIMENSIONS=384
```

#### 模型选项

- `ERNIE-Bot-turbo` - 快速响应
- `ERNIE-Bot-4` - 强大性能
- `ERNIE-Bot` - 标准版本

---

## 💻 本地模型

### Ollama

#### 配置

```bash
LLM_API_KEY=ollama        # 本地不需要真实的 API key
LLM_MODEL=llama2:13b
LLM_BASE_URL=http://localhost:11434/v1
EMBEDDING_MODEL=nomic-embed-text
EMBEDDING_DIMENSIONS=768
```

#### 安装和运行

```bash
# 安装 Ollama
curl -fsSL https://ollama.com/install.sh | sh

# 下载模型
ollama pull llama2:13b
ollama pull nomic-embed-text

# 启动 Ollama 服务
ollama serve
```

#### 支持的模型

- `llama2`, `llama3` - Meta LLaMA
- `mistral` - Mistral AI
- `gemma` - Google Gemma
- `qwen`, `chatglm` - 中文模型
- `nomic-embed-text` - Embedding 模型

---

### vLLM

#### 配置

```bash
LLM_API_KEY=vllm
LLM_MODEL=meta-llama/Meta-Llama-3-8B-Instruct
LLM_BASE_URL=http://localhost:8000/v1
```

#### 安装和运行

```bash
pip install vllm

# 启动服务
python -m vllm.entrypoints.openai.api_server \
    --model meta-llama/Meta-Llama-3-8B-Instruct \
    --host 0.0.0.0 \
    --port 8000
```

---

## 📝 配置模板

### 开发/测试配置

```bash
# 使用便宜的 GPT-3.5-Turbo
LLM_API_KEY=sk-xxxxx
LLM_MODEL=gpt-3.5-turbo
LLM_BASE_URL=https://api.openai.com/v1
EMBEDDING_MODEL=text-embedding-3-small
EMBEDDING_DIMENSIONS=1536
```

### 高性能配置

```bash
# 使用最强的 GPT-4
LLM_API_KEY=sk-xxxxx
LLM_MODEL=gpt-4-turbo-preview
LLM_BASE_URL=https://api.openai.com/v1
EMBEDDING_MODEL=text-embedding-3-large
EMBEDDING_DIMENSIONS=3072
```

### 国内配置（DeepSeek）

```bash
# 使用 DeepSeek，性价比高
LLM_API_KEY=sk-xxxxx
LLM_MODEL=deepseek-chat
LLM_BASE_URL=https://api.deepseek.com
EMBEDDING_MODEL=deepseek-embedding
EMBEDDING_DIMENSIONS=1536
```

### 本地配置（Ollama）

```bash
# 完全本地，免费
LLM_API_KEY=ollama
LLM_MODEL=llama3:8b
LLM_BASE_URL=http://localhost:11434/v1
EMBEDDING_MODEL=nomic-embed-text
EMBEDDING_DIMENSIONS=768
```

---

## ⚠️ 注意事项

### Embedding 维度

不同的 embedding 模型有不同维度：

| 模型 | 维度 |
|-----|------|
| text-embedding-3-small | 1536 |
| text-embedding-3-large | 3072 |
| text-embedding-ada-002 | 1536 |
| 百度文心 | 384 |
| 通义千问 | 1536 |
| DeepSeek | 1536 |
| nomic-embed-text | 768 |

**重要**：更换 embedding 模型后，需要重新生成所有文档的向量。

### 兼容性

- 大部分现代 LLM 服务提供 OpenAI 兼容 API
- 使用 `/v1` 路径通常可以直接工作
- 如果遇到问题，检查 API 文档的具体端点格式

### 成本优化

| 选项 | 成本 | 性能 |
|-----|------|------|
| GPT-3.5-Turbo | 低 | 中 |
| GPT-4 | 高 | 高 |
| 国内模型 (DeepSeek等) | 中-低 | 中-高 |
| 本地模型 (Ollama) | 免费（硬件成本） | 中 |

---

## 🧪 测试配置

配置完成后，测试连接：

```bash
curl http://localhost:8000/api/health
```

如果返回 `{"status":"healthy"...}`，配置成功！

---

## 📚 参考资源

- [OpenAI API 文档](https://platform.openai.com/docs)
- [DeepSeek 文档](https://platform.deepseek.com/docs)
- [通义千问文档](https://help.aliyun.com/zh/dashscope)
- [Ollama 文档](https://ollama.com/docs)
- [vLLM 文档](https://docs.vllm.ai/)
