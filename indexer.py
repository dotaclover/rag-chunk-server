"""
索引构建模块
"""
import json
import argparse
from pathlib import Path
from typing import List, Dict, Any
import numpy as np
import faiss
import httpx
from tqdm import tqdm

import config
from chunker import DocumentChunker


class RAGIndexer:
    """RAG索引构建器"""
    
    def __init__(self, embedding_url: str = config.EMBEDDING_URL):
        self.embedding_url = embedding_url
        self.dimension = config.EMBEDDING_DIM
    
    def get_embedding(self, text: str) -> np.ndarray:
        """调用embedding服务获取向量"""
        try:
            response = httpx.post(
                self.embedding_url,
                json={"input": text, "model": config.EMBEDDING_MODEL},
                timeout=30.0
            )
            response.raise_for_status()
            data = response.json()
            
            # 兼容OpenAI格式
            if "data" in data and len(data["data"]) > 0:
                embedding = data["data"][0]["embedding"]
            else:
                embedding = data.get("embedding", [])
            
            return np.array(embedding, dtype=np.float32)
        
        except Exception as e:
            print(f"Embedding error: {e}")
            # 返回零向量作为fallback
            return np.zeros(self.dimension, dtype=np.float32)
    
    def build_index(self, chunks: List[Dict[str, Any]]) -> tuple:
        """构建FAISS索引"""
        print("\nBuilding embeddings...")
        
        embeddings = []
        metadata_list = []
        
        for chunk in tqdm(chunks):
            # 获取embedding
            embedding = self.get_embedding(chunk["text"])
            embeddings.append(embedding)
            
            # 保存元数据
            metadata = {
                "chunk_id": f"chunk_{len(metadata_list)}",
                "text": chunk["text"],
                "chunk_index": chunk["chunk_index"],
                **chunk["metadata"]
            }
            metadata_list.append(metadata)
        
        # 转为numpy数组
        embeddings_array = np.array(embeddings, dtype=np.float32)
        
        print(f"\nCreating FAISS index (dim={self.dimension})...")
        
        # 创建FAISS索引
        # 使用L2距离的平面索引（适合中小规模数据）
        index = faiss.IndexFlatL2(self.dimension)
        index.add(embeddings_array)
        
        print(f"✓ Index built with {index.ntotal} vectors\n")
        
        return index, metadata_list
    
    def save_index(self, index: faiss.Index, metadata: List[Dict[str, Any]], output_dir: Path):
        """保存索引和元数据"""
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # 保存FAISS索引
        index_path = output_dir / "faiss.index"
        faiss.write_index(index, str(index_path))
        print(f"✓ Index saved: {index_path}")
        
        # 保存元数据
        metadata_path = output_dir / "metadata.json"
        with open(metadata_path, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, ensure_ascii=False, indent=2)
        print(f"✓ Metadata saved: {metadata_path}")
        
        # 保存统计信息
        stats = {
            "total_chunks": len(metadata),
            "dimension": self.dimension,
            "model": config.EMBEDDING_MODEL,
            "sources": list(set(m["source"] for m in metadata))
        }
        stats_path = output_dir / "stats.json"
        with open(stats_path, 'w', encoding='utf-8') as f:
            json.dump(stats, f, ensure_ascii=False, indent=2)
        print(f"✓ Stats saved: {stats_path}\n")
    
    def load_index(self, index_dir: Path) -> tuple:
        """加载索引和元数据"""
        index_path = index_dir / "faiss.index"
        metadata_path = index_dir / "metadata.json"
        
        if not index_path.exists() or not metadata_path.exists():
            raise FileNotFoundError(f"Index not found in {index_dir}")
        
        # 加载FAISS索引
        index = faiss.read_index(str(index_path))
        
        # 加载元数据
        with open(metadata_path, 'r', encoding='utf-8') as f:
            metadata = json.load(f)
        
        return index, metadata


def main():
    parser = argparse.ArgumentParser(description="Build RAG index from documents")
    parser.add_argument("--data", type=str, default="data", help="Data directory")
    parser.add_argument("--output", type=str, default="index", help="Output directory")
    parser.add_argument("--strategy", type=str, default="recursive", 
                       choices=["fixed", "semantic", "recursive"],
                       help="Chunking strategy")
    parser.add_argument("--chunk-size", type=int, default=500, help="Chunk size")
    parser.add_argument("--chunk-overlap", type=int, default=100, help="Chunk overlap")
    
    args = parser.parse_args()
    
    data_dir = Path(args.data)
    output_dir = Path(args.output)
    
    if not data_dir.exists():
        print(f"Error: Data directory not found: {data_dir}")
        return
    
    print("=" * 60)
    print("RAG Index Builder")
    print("=" * 60)
    print(f"Data directory: {data_dir}")
    print(f"Output directory: {output_dir}")
    print(f"Strategy: {args.strategy}")
    print(f"Chunk size: {args.chunk_size}")
    print(f"Chunk overlap: {args.chunk_overlap}")
    print("=" * 60)
    
    # 1. 分块
    chunker = DocumentChunker(
        chunk_size=args.chunk_size,
        chunk_overlap=args.chunk_overlap,
        strategy=args.strategy
    )
    chunks = chunker.process_directory(data_dir)
    
    if not chunks:
        print("Error: No chunks created")
        return
    
    # 2. 构建索引
    indexer = RAGIndexer()
    index, metadata = indexer.build_index(chunks)
    
    # 3. 保存索引
    indexer.save_index(index, metadata, output_dir)
    
    print("=" * 60)
    print("✓ Index build complete!")
    print("=" * 60)


if __name__ == "__main__":
    main()
