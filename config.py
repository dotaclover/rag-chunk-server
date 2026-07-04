"""
配置文件
"""
import os
from pathlib import Path

# 项目根目录
BASE_DIR = Path(__file__).parent

# Embedding服务配置
EMBEDDING_MODEL = "bge-small-zh-v1.5"
EMBEDDING_DIM = 512
EMBEDDING_URL = os.getenv("EMBEDDING_URL", "http://127.0.0.1:9092/v1/embeddings")

# Chunking配置
CHUNK_SIZE = 500  # 字符数
CHUNK_OVERLAP = 100  # 重叠字符数
CHUNK_STRATEGY = "recursive"  # fixed, semantic, recursive

# 中文分隔符（按优先级）
CHINESE_SEPARATORS = [
    "\n\n",      # 段落
    "\n",        # 换行
    "。",        # 句号
    "！",        # 感叹号
    "？",        # 问号
    "；",        # 分号
    "，",        # 逗号
    " ",         # 空格
    ""           # 字符
]

# 服务配置
HOST = "0.0.0.0"
PORT = 9094

# 数据目录
DATA_DIR = BASE_DIR / "data"
INDEX_DIR = BASE_DIR / "index"
STATIC_DIR = BASE_DIR / "static"

# 索引文件
INDEX_PATH = INDEX_DIR / "faiss.index"
METADATA_PATH = INDEX_DIR / "metadata.json"

# 支持的文档格式
SUPPORTED_FORMATS = [".txt", ".docx", ".pdf", ".md"]

# 创建必要的目录
DATA_DIR.mkdir(exist_ok=True)
INDEX_DIR.mkdir(exist_ok=True)
STATIC_DIR.mkdir(exist_ok=True)
