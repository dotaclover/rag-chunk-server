# 快速参考

## 🚀 一键启动

```bash
cd c:\code\go-agent-studio\temp_rag_chunk

# 1. 安装依赖（首次）
pip install -r requirements.txt

# 2. 构建索引（首次或数据更新后）
build_index.bat

# 3. 启动服务
start.bat

# 4. 访问
http://127.0.0.1:9094
```

## 📊 服务状态

| 服务 | 端口 | 状态 | URL |
|------|------|------|-----|
| Embedding | 9092 | ✅ | http://127.0.0.1:9092 |
| RAG (JSONL) | 9093 | ✅ | http://127.0.0.1:9093 |
| RAG (Chunk) | 9094 | ✅ | http://127.0.0.1:9094 |

## 🔧 常用命令

### 索引管理
```bash
# 构建索引（recursive策略）
python indexer.py --data data --output index --strategy recursive

# 构建索引（fixed策略）
python indexer.py --data data --output index --strategy fixed --chunk-size 300

# 构建索引（semantic策略）
python indexer.py --data data --output index --strategy semantic
```

### 服务管理
```bash
# 启动服务（默认端口9094）
python server.py

# 指定端口
python server.py --port 9095

# 开发模式（自动重载）
python server.py --reload
```

### 测试
```bash
# 基础搜索测试
python test_search.py

# 对比测试（JSONL vs Chunk）
python compare_test.py
```

## 🔍 API快速测试

### 状态检查
```bash
curl http://127.0.0.1:9094/api/status
```

### 搜索（PowerShell）
```powershell
$body = @{query="试用期多久";top_k=5} | ConvertTo-Json
Invoke-RestMethod -Uri "http://127.0.0.1:9094/api/search" -Method Post -Body $body -ContentType "application/json"
```

### 获取统计
```bash
curl http://127.0.0.1:9094/api/stats
```

## 📈 当前配置

```
文档数量: 19个
Chunk数量: 531个
分块策略: recursive
Chunk大小: 500字符
重叠大小: 100字符
Embedding: bge-small-zh-v1.5 (512维)
索引类型: FAISS L2
```

## 🎯 测试查询

```
"试用期多久"           → 61-66% 相似度
"加班工资怎么算"       → 58-59% 相似度
"女职工产假"           → 64-66% 相似度
"年假有几天"           → 59-61% 相似度
```

## 📁 项目结构

```
temp_rag_chunk/
├── server.py          ← 主服务
├── chunker.py         ← 分块逻辑
├── indexer.py         ← 索引构建
├── config.py          ← 配置
├── static/
│   └── index.html     ← Web界面
├── data/              ← 原始文档（19个文件）
└── index/             ← FAISS索引（531 chunks）
```

## 🔄 两个方案对比

| 特性 | JSONL (9093) | Chunk (9094) |
|------|--------------|--------------|
| 语言 | Go | Python |
| 准备 | 需预处理 | 直接使用 ✓ |
| 格式 | JSONL | TXT/DOCX/PDF ✓ |
| 精度 | 71% ✓ | 66% |
| 速度 | 50ms ✓ | 80ms |
| 灵活 | 低 | 高 ✓ |

## 🛠️ 调优建议

### 提高精度
```bash
# 减小chunk_size，增加granularity
python indexer.py --chunk-size 300 --chunk-overlap 50

# 切换策略
python indexer.py --strategy semantic
```

### 提高召回
```bash
# 增大chunk_size，包含更多上下文
python indexer.py --chunk-size 800 --chunk-overlap 200
```

### 平衡
```bash
# 推荐配置（当前）
python indexer.py --chunk-size 500 --chunk-overlap 100 --strategy recursive
```

## ❗ 常见问题

**Q: 端口已被占用**
```bash
# 查看端口占用
netstat -ano | findstr :9094

# 更换端口
python server.py --port 9095
```

**Q: embedding服务未启动**
```bash
# 启动embedding服务
cd C:\code\acfunc-demos\projects\acflow-embeding
python server.py
```

**Q: 索引未加载**
```bash
# 重建索引
python indexer.py --data data --output index
```

**Q: 搜索结果不准确**
```bash
# 尝试不同策略
python indexer.py --strategy semantic
# 或
python indexer.py --strategy fixed --chunk-size 600
```

## 📚 更多文档

- [README.md](README.md) - 项目说明
- [QUICKSTART.md](QUICKSTART.md) - 快速开始
- [COMPARISON.md](COMPARISON.md) - 详细对比分析
- [TEST_RESULTS.md](TEST_RESULTS.md) - 测试报告

## 🎉 成功标志

✅ 依赖安装完成  
✅ 数据复制完成（19个文件）  
✅ 索引构建完成（531 chunks，43秒）  
✅ 9094服务启动成功  
✅ API测试通过  
✅ Web界面正常  
✅ 对比测试完成  

**项目状态**: 🟢 就绪
