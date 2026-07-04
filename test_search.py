"""测试搜索API"""
import httpx
import json

def test_search(query, top_k=3):
    url = "http://127.0.0.1:9094/api/search"
    data = {"query": query, "top_k": top_k}
    
    response = httpx.post(url, json=data, timeout=30.0)
    result = response.json()
    
    print(f"\n查询: {result['query']}")
    print(f"找到 {result['total']} 个结果\n")
    print("=" * 80)
    
    for i, item in enumerate(result['results'], 1):
        print(f"\n[{i}] {item['source']}")
        print(f"    Chunk ID: {item['chunk_id']}")
        print(f"    相似度: {item['score']:.4f} ({item['score']*100:.1f}%)")
        print(f"    Chunk索引: {item['metadata']['chunk_index']}")
        print(f"    内容: {item['text'][:200]}...")
        print("-" * 80)

if __name__ == "__main__":
    # 测试多个查询
    queries = [
        "试用期多久",
        "加班工资怎么算",
        "女职工产假",
        "年假有几天"
    ]
    
    for query in queries:
        test_search(query, top_k=3)
        print("\n")
