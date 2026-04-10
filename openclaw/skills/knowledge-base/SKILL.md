---
name: knowledge_base
description: Local knowledge base with directional classification retrieval for document search and management.
metadata:
  openclaw:
    requires:
      bins:
        - python
      config:
        - knowledge_base_url
---

# Knowledge Base Skill

## Overview

This skill enables the agent to search and manage a local knowledge base with intelligent three-stage retrieval: classification → keyword matching → vector similarity.

## Prerequisites

The Knowledge Base API service must be running at `KOWLEDGE_BASE_URL` (default: `http://localhost:8000`).

## Installation

1. Copy this skill directory to your OpenClaw workspace:
   ```bash
   mkdir -p ~/.openclaw/workspace/skills
   cp -r path/to/knowledge-base ~/.openclaw/workspace/skills/
   ```

2. Ensure the Knowledge Base API is running:
   ```bash
   cd path/to/knowledge-base/backend
   python -m venv venv
   source venv/bin/activate  # or venv\Scripts\activate on Windows
   pip install -r requirements.txt
   python -m uvicorn src.main:app --host 0.0.0.0 --port 8000
   ```

3. Restart OpenClaw to load the skill:
   ```bash
   openclaw gateway restart
   # Or start a new chat session with: /new
   ```

## Usage

When the user asks about documents, requires information from files, or needs to retrieve knowledge:

1. **Search the knowledge base** first for the query
2. Use the retrieved information to answer the question
3. If more information is needed, suggest adding the relevant document

## Available Tools

### `curl` for API calls

Use `curl` to interact with the Knowledge Base API:

#### Search Documents

```bash
curl -X POST $KNOWLEDGE_BASE_URL/api/search \
  -H "Content-Type: application/json" \
  -d '{"query":"<search query>","top_k":5}'
```

**Parameters:**
- `query` (required): The search term (required)
- `top_k` (optional): Number of results, default 5
- `category` (optional): Specific category like "技术文档" (Technical Docs), "产品管理" (Product Management), "公司制度" (Company Policy)

#### List Categories

```bash
curl $KNOWLEDGE_BASE_URL/api/categories
```

Returns available categories with their keywords.

#### Get Document Details

```bash
curl $KNOWLEDGE_BASE_URL/api/documents/<doc_id>
```

Replace `<doc_id>` with the document ID from search results.

#### Add a Document

```bash
curl -X POST $KNOWLEDGE_BASE_URL/api/documents/add \
  -H "Content-Type: application/json" \
  -d '{"file_path":"/path/to/document.pdf"}'
```

Supported file formats: PDF, Markdown, TXT, HTML, DOCX.

## Workflow Example

**User Question:** "What is the API rate limiting strategy?"

**Agent Response Pattern:**
1. Search the knowledge base for "API rate limiting" or "API 限流"
2. Parse the search results
3. Extract the relevant information from the document summaries
4. Present the answer with source references

## When to Use This Skill

Use the Knowledge Base skill when:
- User asks questions that might be answered in documentation
- User mentions specific documents, files, or knowledge areas
- User needs information about APIs, policies, procedures, or technical documentation
- User asks about system architecture, company rules, or product features

## Supported File Types

- `.pdf` - PDF documents
- `.md` / `.markdown` - Markdown files
- `.txt` - Plain text files
- `.html` / `.htm` - HTML pages
- `.docx` - Microsoft Word documents

## Categories

The knowledge base is organized into these directional categories:

1. **技术文档** (Technical Documents)
   - Keywords: API, 接口, Code, 编程, Development, Database, Algorithms, Architecture

2. **产品管理** (Product Management)
   - Keywords: Requirements, 用户, Feedback, Planning, Roadmap, Features, Versions

3. **公司制度** (Company Policy)
   - Keywords: Policies, Rules, Processes, Guidelines, Manuals, Handbooks

## Response Guidelines

When providing results from the knowledge base:
1. Always mention the source document name
2. Include relevant summaries from the search results
3. Reference specific details when available
4. Indicate if more information might exist in related documents

## Troubleshooting

**Issue:** API connection failed
- Verify the Knowledge Base service is running
- Check `KNOWLEDGE_BASE_URL` environment variable
- Ensure the service is accessible from your network

**Issue:** No results found
- Try different search terms or keywords
- Check if the document has been added to the knowledge base
- Specify a general category to broaden the search

**Issue:** Add document failed
- Verify the file path is correct and accessible
- Check if the document is in a supported format
- Ensure the file is not too large (max 50MB by default)
