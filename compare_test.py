"""对比测试：JSONL (9093) vs Chunk (9094)"""
import httpx
import json

def search_jsonl(query, top_k=3):
    """JSONL版本搜索"""
    url = "http://127.0.0.1:9093/api/search"
    data = {"query": query, "top_k": top_k}
    response = httpx.post(url, json=data, timeout=30.0)
    return response.json()

def search_chunk(query, top_k=3):
    """Chunk版本搜索"""
    url = "http://127.0.0.1:9094/api/search"
    data = {"query": query, "top_k": top_k}
    response = httpx.post(url, json=data, timeout=30.0)
    return response.json()

def compare(query):
    print(f"\n{'='*80}")
    print(f"查询: {query}")
    print(f"{'='*80}")
    
    # JSONL版本
    print(f"\n【JSONL版本 (9093) - 按条款预分】")
    print("-" * 80)
    try:
        result = search_jsonl(query, 3)
        for i, item in enumerate(result['results'], 1):
            print(f"\n{i}. {item['title']} - {item['section']}")
            print(f"   来源: {item['source']}")
            print(f"   相似度: {item['score']:.4f} ({item['score']*100:.1f}%)")
            print(f"   内容: {item['text'][:150]}...")
    except Exception as e:
        print(f"   错误: {e}")
    
    # Chunk版本
    print(f"\n\n【Chunk版本 (9094) - 动态分块】")
    print("-" * 80)
    try:
        result = search_chunk(query, 3)
        for i, item in enumerate(result['results'], 1):
            print(f"\n{i}. {item['source']}")
            print(f"   Chunk: #{item['metadata']['chunk_index']}")
            print(f"   相似度: {item['score']:.4f} ({item['score']*100:.1f}%)")
            print(f"   内容: {item['text'][:150]}...")
    except Exception as e:
        print(f"   错误: {e}")
    
    print("\n")

if __name__ == "__main__":
    queries = [
        "试用期最长多久",
        "加班工资如何计算",
        "女职工产假有几天"
    ]
    
    for query in queries:
        compare(query)
    
    print(f"\n{'='*80}")
    print("对比总结:")
    print("- JSONL: 精确定位到法条，结构化信息完整")
    print("- Chunk: 灵活分块，可能包含更多上下文")
    print(f"{'='*80}\n")
