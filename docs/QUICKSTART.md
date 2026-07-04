# 快速开始指南

## 1. 安装依赖

```bash
pip install -r requirements.txt
```

## 2. 准备数据

将文档放入 `data/` 目录，支持格式：
- `.txt` - 纯文本
- `.docx` - Word文档
- `.pdf` - PDF文档
- `.md` - Markdown文档

**快捷方式**：运行 `build_index.bat` 自动从源目录复制文档

或手动复制：
```bash
mkdir data
copy "C:\code\others\ai-rag-demo\data\*.txt" data\
copy "C:\code\others\ai-rag-demo\data\*.docx" data\
```

## 3. 启动Embedding服务

确保 embedding 服务正在运行（端口 9092）：

```bash
cd C:\code\acfunc-demos\projects\acflow-embeding
python server.py
```

## 4. 构建索引

```bash
# 使用默认配置（recursive策略，500字符块，100字符重叠）
python indexer.py --data data --output index

# 或自定义配置
python indexer.py --data data --output index --strategy fixed --chunk-size 300 --chunk-overlap 50
```

**Chunking策略选择**：
- `fixed` - 固定大小分块（简单快速）
- `semantic` - 语义分块（按段落）
- `recursive` - 递归分块（推荐，智能分割）

## 5. 启动服务

```bash
# 方法1：使用批处理脚本
start.bat

# 方法2：直接运行Python
python server.py --port 9094

# 方法3：开发模式（自动重载）
python server.py --port 9094 --reload
```

## 6. 访问界面

打开浏览器访问：http://127.0.0.1:9094

## API 测试

### 搜索
```bash
curl -X POST http://127.0.0.1:9094/api/search ^
  -H "Content-Type: application/json" ^
  -d "{\"query\":\"试用期多久\",\"top_k\":5}"
```

### 检查状态
```bash
curl http://127.0.0.1:9094/api/status
```

### 获取统计
```bash
curl http://127.0.0.1:9094/api/stats
```

### 重建索引（不停机）
```bash
curl -X POST http://127.0.0.1:9094/api/rebuild ^
  -H "Content-Type: application/json" ^
  -d "{\"strategy\":\"semantic\",\"chunk_size\":600,\"chunk_overlap\":120}"
```

## 常见问题

### Q1: 索引构建很慢
A: 索引构建需要调用embedding服务，每个chunk约需0.5秒。可以：
- 减少文档数量
- 增大chunk_size（减少chunk数量）
- 使用更快的embedding模型

### Q2: 搜索结果不准确
A: 尝试：
- 调整chunk_size（500-1000字符）
- 调整chunk_overlap（100-200字符）
- 切换chunking策略
- 检查embedding服务是否正常

### Q3: 端口冲突
A: 修改config.py中的PORT，或启动时指定：
```bash
python server.py --port 9095
```

### Q4: 内存不足
A: 对于大量文档：
- 分批处理
- 使用FAISS的IVF索引（需修改indexer.py）
- 增加系统内存

## 与JSONL版本对比

| 特性 | JSONL (9093) | Chunk (9094) |
|------|-------------|-------------|
| 数据准备 | 需预处理成JSONL | 直接使用原始文档 |
| 文档格式 | 仅JSONL | TXT/DOCX/PDF/MD |
| 分块方式 | 预定义 | 动态可调 |
| 索引速度 | 快 | 较慢 |
| 搜索速度 | 快 | 稍慢 |
| 灵活性 | 低 | 高 |
| 适用场景 | 结构化数据 | 通用文档 |

## 下一步

- 实验不同的chunking策略
- 调整chunk_size和overlap参数
- 添加更多文档格式支持
- 比较与JSONL版本的检索效果
- 优化embedding和搜索性能
