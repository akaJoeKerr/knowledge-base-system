# Knowledge Base MCP Server

MCP (Model Context Protocol) Server for local knowledge base integration with Claude Code.

## Features

- 🔍 Intelligent knowledge base search with directional classification
- 📄 Document addition and management
- 🏷️ Category and keyword based retrieval
- 🔗 Seamless integration with Claude Code via MCP protocol

## Installation

```bash
npm install
npm run build
```

## Usage

### Claude Code Configuration

Add to your `.claude/settings.json`:

```json
{
  "mcpServers": {
    "knowledge-base": {
      "command": "node",
      "args": ["/path/to/mcp-server/dist/index.js"],
      "env": {
        "KNOWLEDGE_BASE_URL": "http://localhost:8000"
      }
    }
  }
}
```

### Running the Server

```bash
npm start
```

## Available Tools

### `knowledge_search`
Search the knowledge base with intelligent retrieval.

**Parameters:**
- `query` (required): Search query text
- `top_k` (optional): Number of results (default: 5)
- `category` (optional): Specific category direction

### `add_document`
Add a new document to the knowledge base.

**Parameters:**
- `file_path` (required): Path to the document file

### `list_categories`
List all available category directions.

**Parameters:** None

## Development

```bash
npm run dev    # Watch mode
npm run build  # Build TypeScript
npm start      # Run built server
```

## Architecture

```
Claude Code (MCP Client)
    ↓ stdio
MCP Server (TypeScript)
    ↓ HTTP
Knowledge Base API (FastAPI)
    ↓
ChromaDB + SQLite
```

## License

MIT
