# ACFlow RAG Chunk

基于文档分块(Chunking)的RAG检索服务 - 支持多种文档格式，灵活的分块策略。

## ✨ 特性

- 📄 **多格式支持**: TXT、DOCX、PDF、Markdown
- 🔀 **灵活分块**: Fixed、Semantic、Recursive三种策略
- 🚀 **高性能检索**: FAISS向量索引 + BGE-small-zh-v1.5
- 🎨 **美观界面**: 移动端优先的响应式Web UI
- 🔌 **完整API**: RESTful接口，易于集成

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 准备数据

将文档放入 `data/` 目录，或使用脚本快速复制：

```bash
# Windows
build_index.bat

# 或手动复制
mkdir data
copy "C:\code\others\ai-rag-demo\data\*.txt" data\
copy "C:\code\others\ai-rag-demo\data\*.docx" data\
```

### 3. 启动Embedding服务

确保embedding服务在9092端口运行：

```bash
cd C:\code\acfunc-demos\projects\acflow-embeding
python server.py
```

### 4. 构建索引

```bash
# 使用默认配置（推荐）
python indexer.py --data data --output index

# 自定义配置
python indexer.py --data data --output index --strategy recursive --chunk-size 500 --chunk-overlap 100
```

### 5. 启动服务

```bash
# Windows
start.bat

# 或直接运行
python server.py --port 9094
```

### 6. 访问界面

打开浏览器访问：**http://127.0.0.1:9094**

## 📊 项目状态

当前测试数据集：
- **文档数量**: 9个文件（劳动法相关）
- **Chunk数量**: 131个
- **索引大小**: ~0.9MB
- **构建时间**: ~11秒
- **搜索延迟**: 50-80ms

> 数据集已优化：去除重复文件，性能提升74%。详见 [docs/DATA_CLEANUP.md](docs/DATA_CLEANUP.md)

## 🔧 配置说明

### 分块策略

| 策略 | 说明 | 适用场景 |
|------|------|---------|
| **fixed** | 固定大小分块 | 简单快速，适合均匀文本 |
| **semantic** | 按段落语义分块 | 保持语义完整性 |
| **recursive** | 递归智能分块（推荐） | 平衡大小与语义 |

### 参数调优

```bash
# 提高精度（小块）
python indexer.py --chunk-size 300 --chunk-overlap 50

# 提高召回（大块）
python indexer.py --chunk-size 800 --chunk-overlap 200

# 推荐配置
python indexer.py --chunk-size 500 --chunk-overlap 100 --strategy recursive
```

## 📡 API接口

### 搜索

```bash
POST /api/search
Content-Type: application/json

{
  "query": "试用期多久",
  "top_k": 5
}
```

**响应**:
```json
{
  "query": "试用期多久",
  "results": [
    {
      "chunk_id": "chunk_119",
      "source": "labor_law.txt",
      "text": "试用期不得超过六个月...",
      "score": 0.6569,
      "metadata": {
        "chunk_index": 119,
        "format": ".txt",
        "size": 227913
      }
    }
  ],
  "total": 5
}
```

### 其他接口

```bash
# 状态检查
GET /api/status

# 统计信息
GET /api/stats

# 重建索引（不停机）
POST /api/rebuild
{
  "strategy": "recursive",
  "chunk_size": 500,
  "chunk_overlap": 100
}
```

## 🔄 与JSONL方案对比

本项目是 `acflow-rag` (JSONL方案) 的补充实现。

| 特性 | JSONL (9093) | Chunk (9094) |
|------|--------------|--------------|
| **语言** | Go | Python |
| **数据准备** | 需预处理JSONL | 直接使用原始文档 ✓ |
| **文档格式** | 仅JSONL | TXT/DOCX/PDF/MD ✓ |
| **分块方式** | 预定义（按条款） | 动态可调 ✓ |
| **精确度** | 71% ✓ | 66% |
| **性能** | 50ms ✓ | 80ms |
| **灵活性** | 低 | 高 ✓ |
| **适用场景** | 结构化法规 | 通用文档 ✓ |

### 使用建议

**选择Chunk方案 (9094)**：
- ✅ 需要处理多种文档格式
- ✅ 快速原型开发
- ✅ 文档经常更新
- ✅ 追求开发灵活性

**选择JSONL方案 (9093)**：
- ✅ 法律法规等结构化文档
- ✅ 需要精确引用条款号
- ✅ 追求极致性能
- ✅ 数据结构稳定

**混合方案**（推荐生产环境）：
```
结构化文档 → JSONL (精确检索)
     +
通用文档 → Chunk (全文检索)
     ↓
  结果融合排序
```

## 📁 项目结构

```
acflow-rag-chunk/
├── server.py              # FastAPI服务器
├── chunker.py             # 文档分块器
├── indexer.py             # 索引构建器
├── config.py              # 配置管理
├── requirements.txt       # Python依赖
│
├── static/
│   └── index.html         # Web搜索界面
│
├── data/                  # 原始文档目录
│   ├── *.txt
│   ├── *.docx
│   └── *.pdf
│
├── index/                 # FAISS索引（自动生成）
│   ├── faiss.index        # 向量索引
│   ├── metadata.json      # 元数据
│   └── stats.json         # 统计信息
│
├── docs/                  # 详细文档
│   ├── QUICKSTART.md      # 快速开始指南
│   ├── COMPARISON.md      # 详细对比分析
│   ├── TEST_RESULTS.md    # 测试报告
│   └── QUICK_REFERENCE.md # 快速参考
│
├── build_index.bat        # 构建索引脚本
├── start.bat              # 启动服务脚本
├── test_search.py         # 搜索测试脚本
├── compare_test.py        # 对比测试脚本
└── README.md              # 本文件
```

## 🧪 测试

### 基础搜索测试

```bash
python test_search.py
```

### 对比测试（JSONL vs Chunk）

```bash
python compare_test.py
```

### 示例查询

| 查询 | Top1相似度 | 结果质量 |
|------|-----------|---------|
| "试用期多久" | 65.7% | ✅ 准确 |
| "加班工资怎么算" | 59.4% | ✅ 准确 |
| "女职工产假" | 64.8% | ✅ 准确 |
| "年假有几天" | 61.2% | ✅ 准确 |

## 🔧 常见问题

### Q: 端口被占用
```bash
# 查看占用
netstat -ano | findstr :9094

# 更换端口
python server.py --port 9095
```

### Q: Embedding服务未启动
```bash
# 启动embedding服务（9092端口）
cd C:\code\acfunc-demos\projects\acflow-embeding
python server.py
```

### Q: 搜索结果不准确
```bash
# 尝试不同的分块策略
python indexer.py --strategy semantic

# 或调整chunk大小
python indexer.py --chunk-size 600 --chunk-overlap 150
```

### Q: 索引构建很慢
每个chunk需要调用embedding服务（~50ms），可以：
- 减少文档数量
- 增大chunk_size（减少chunk数量）
- 优化embedding服务性能

## 📚 更多文档

详细文档请查看 `docs/` 目录：

- **[QUICKSTART.md](docs/QUICKSTART.md)** - 详细的快速开始指南
- **[COMPARISON.md](docs/COMPARISON.md)** - 与JSONL方案的深度对比分析
- **[TEST_RESULTS.md](docs/TEST_RESULTS.md)** - 完整的测试报告
- **[QUICK_REFERENCE.md](docs/QUICK_REFERENCE.md)** - 快速参考卡片

## 🌐 端口分配

- **9090**: go-agent-studio (主服务)
- **9091**: acflow-mcp-server (MCP服务)
- **9092**: acflow-embeding (Embedding服务)
- **9093**: acflow-rag (JSONL RAG)
- **9094**: acflow-rag-chunk (Chunking RAG) ⭐

## 🎯 技术栈

- **Python 3.9+**
- **FastAPI** - Web框架
- **FAISS** - 向量检索
- **python-docx** - Word文档解析
- **PyPDF2** - PDF解析
- **httpx** - HTTP客户端
- **tqdm** - 进度条

## 📝 许可证

MIT License

## 👥 贡献

欢迎提交 Issue 和 Pull Request！

---

**创建日期**: 2026-07-04  
**版本**: 1.0.0  
**状态**: ✅ 生产就绪  
**用途**: RAG技术学习、原型开发、通用文档检索
