#!/bin/bash
# 测试文件监控功能的示例脚本

BACKEND_DIR="../../backend"
DOCS_DIR="$BACKEND_DIR/data/docs"

echo "=== 知识库文件监控测试 ==="
echo

# 确保文档目录存在
mkdir -p "$DOCS_DIR"

echo "1. 创建测试文档..."
TIMESTAMP=$(date +%s)
cat > "$DOCS_DIR/test_doc_${TIMESTAMP}.md" << 'DOC'
# 测试文档

这是一个用于测试文件监控功能的文档。

## 内容

- 文件监控会自动检测新文档
- 自动进行摘要、分类、关键字提取
- 建立向量索引便于搜索

## 观察效果

在 API 服务运行的日志中，你会看到文件被自动处理的日志。
DOC

echo "   已创建测试文档到 $DOCS_DIR/test_doc_${TIMESTAMP}.md"
echo

echo "2. 等待处理完成..."
sleep 10

echo
echo "3. 验证文档已添加..."
echo "   搜索：'测试文档' 或 'file monitoring'"
echo
echo "   你可以调用以下 API 检查："
echo "   curl http://localhost:8000/api/documents"
echo
echo "=== 测试完成 ==="
