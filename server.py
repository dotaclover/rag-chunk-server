"""
RAG Chunk 检索服务器
"""
import json
import argparse
from pathlib import Path
from typing import List, Dict, Any
import numpy as np
import faiss
import httpx
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

import config
from indexer import RAGIndexer
from chunker import DocumentChunker


# 数据模型
class SearchRequest(BaseModel):
    query: str
    top_k: int = 5


class RebuildRequest(BaseModel):
    strategy: str = "recursive"
    chunk_size: int = 500
    chunk_overlap: int = 100


class SearchResult(BaseModel):
    chunk_id: str
    source: str
    text: str
    score: float
    metadata: Dict[str, Any]


class SearchResponse(BaseModel):
    query: str
    results: List[SearchResult]
    total: int


# 全局变量
app = FastAPI(title="ACFlow RAG Chunk", version="1.0.0")
index: faiss.Index = None
metadata: List[Dict[str, Any]] = None
indexer: RAGIndexer = None


@app.on_event("startup")
async def startup_event():
    """启动时加载索引"""
    global index, metadata, indexer
    
    indexer = RAGIndexer()
    
    # 尝试加载现有索引
    if config.INDEX_PATH.exists():
        try:
            print(f"Loading index from {config.INDEX_DIR}")
            index, metadata = indexer.load_index(config.INDEX_DIR)
            print(f"✓ Loaded {len(metadata)} chunks")
        except Exception as e:
            print(f"Failed to load index: {e}")
            print("Please run: python indexer.py --data data/ --output index/")
    else:
        print(f"Index not found at {config.INDEX_PATH}")
        print("Please run: python indexer.py --data data/ --output index/")


@app.get("/", response_class=HTMLResponse)
async def root():
    """首页"""
    html_file = config.STATIC_DIR / "index.html"
    if html_file.exists():
        return HTMLResponse(content=html_file.read_text(encoding='utf-8'))
    else:
        return HTMLResponse(content="<h1>ACFlow RAG Chunk</h1><p>Please create static/index.html</p>")


@app.post("/api/search", response_model=SearchResponse)
async def search(request: SearchRequest):
    """搜索接口"""
    if index is None or metadata is None:
        raise HTTPException(status_code=503, detail="Index not loaded")
    
    # 获取查询向量
    try:
        query_embedding = indexer.get_embedding(request.query)
        query_embedding = np.array([query_embedding], dtype=np.float32)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Embedding error: {e}")
    
    # FAISS搜索
    top_k = min(request.top_k, 20)  # 限制最大20
    distances, indices = index.search(query_embedding, top_k)
    
    # 构建结果
    results = []
    for i, (dist, idx) in enumerate(zip(distances[0], indices[0])):
        if idx == -1:  # FAISS返回-1表示无结果
            continue
        
        meta = metadata[idx]
        
        # L2距离转为相似度分数 (0-1)
        # L2距离越小越相似，转换为分数
        score = 1 / (1 + float(dist))
        
        result = SearchResult(
            chunk_id=meta["chunk_id"],
            source=meta["source"],
            text=meta["text"][:500],  # 限制显示长度
            score=round(score, 4),
            metadata={
                "chunk_index": meta["chunk_index"],
                "format": meta.get("format", ""),
                "size": meta.get("size", 0)
            }
        )
        results.append(result)
    
    return SearchResponse(
        query=request.query,
        results=results,
        total=len(results)
    )


@app.get("/api/status")
async def status():
    """状态检查"""
    return {
        "loaded": index is not None and metadata is not None,
        "chunks": len(metadata) if metadata else 0,
        "dimension": config.EMBEDDING_DIM,
        "model": config.EMBEDDING_MODEL,
        "index_path": str(config.INDEX_PATH),
        "chunk_strategy": config.CHUNK_STRATEGY,
        "chunk_size": config.CHUNK_SIZE
    }


@app.post("/api/rebuild")
async def rebuild_index(request: RebuildRequest):
    """重建索引"""
    global index, metadata
    
    try:
        # 1. 分块
        chunker = DocumentChunker(
            chunk_size=request.chunk_size,
            chunk_overlap=request.chunk_overlap,
            strategy=request.strategy
        )
        chunks = chunker.process_directory(config.DATA_DIR)
        
        if not chunks:
            raise HTTPException(status_code=400, detail="No documents found")
        
        # 2. 构建索引
        index, metadata = indexer.build_index(chunks)
        
        # 3. 保存索引
        indexer.save_index(index, metadata, config.INDEX_DIR)
        
        return {
            "success": True,
            "chunks": len(chunks),
            "strategy": request.strategy,
            "chunk_size": request.chunk_size
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/stats")
async def get_stats():
    """获取统计信息"""
    stats_path = config.INDEX_DIR / "stats.json"
    if stats_path.exists():
        with open(stats_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    else:
        raise HTTPException(status_code=404, detail="Stats not found")


def main():
    parser = argparse.ArgumentParser(description="RAG Chunk Server")
    parser.add_argument("--host", type=str, default=config.HOST, help="Host")
    parser.add_argument("--port", type=int, default=config.PORT, help="Port")
    parser.add_argument("--reload", action="store_true", help="Auto reload")
    
    args = parser.parse_args()
    
    import uvicorn
    
    print("=" * 60)
    print("ACFlow RAG Chunk Server")
    print("=" * 60)
    print(f"🌐 URL: http://127.0.0.1:{args.port}")
    print(f"📚 Chunk Strategy: {config.CHUNK_STRATEGY}")
    print(f"📏 Chunk Size: {config.CHUNK_SIZE}")
    print(f"🔗 Embedding URL: {config.EMBEDDING_URL}")
    print("=" * 60)
    
    uvicorn.run(
        "server:app",
        host=args.host,
        port=args.port,
        reload=args.reload
    )


if __name__ == "__main__":
    main()
