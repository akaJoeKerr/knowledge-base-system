#!/bin/bash

# OpenClow Skill 安装脚本

SKILL_NAME="knowledge-base"
SKILL_DIR="$(cd "$(dirname "$0")" | pwd)/skills/knowledge-base"

echo "Installing OpenClow Skill: $SKILL_NAME"
echo "==================================="
echo

# 检查 skill 目录是否存在
if [ ! -d "$SKILL_DIR" ]; then
    echo "Error: Skill directory not found at $SKILL_DIR"
    exit 1
fi

echo "✓ Skill directory found: $SKILL_DIR"
echo

# 创建 OpenClow 工作区目录
OPENCLOW_WORKSPACE="$HOME/.openclow/workspace/skills"
echo "Creating OpenClow workspace directory: $OPENCLOW_WORKSPACE"
mkdir -p "$OPENCLOW_WORKSPACE"

# 复制 skill 到工作区
echo "Copying skill to workspace..."
cp -r "$SKILL_DIR" "$OPENCLOW_WORKSPACE/"

if [ $? -eq 0 ]; then
    echo "✓ Skill installed successfully to $OPENCLOW_WORKSPACE/$SKILL_NAME"
else
    echo "✗ Failed to install skill"
    exit 1
fi

echo
echo "==================================="
echo "Installation complete!"
echo
echo "Next steps:"
echo "1. Restart OpenClow to load the skill:"
echo "   openclow gateway restart"
echo "   or start a new chat with: /new"
echo
echo "2. Verify the skill is loaded:"
echo "   openclow skills list"
echo
echo "3. Start the Knowledge Base API:"
echo "   cd backend"
echo "   python -m venv venv"
echo "   source venv/bin/activate"
echo "   pip install -r requirements.txt"
echo "   python -m uvicorn src.main:app --host 0.0.0.0 --port 8000"
echo
echo "4. Test the skill:"
echo "   openclow agent --message '搜索关于API限流的文档'"
echo
