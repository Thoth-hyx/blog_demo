import httpx
import asyncio

async def test_api():
    base_url = "http://localhost:9000"
    
    async with httpx.AsyncClient() as client:
        print("=== 测试文章API ===\n")
        
        try:
            response = await client.get(f"{base_url}/api/articles/")
            print(f"GET /api/articles/ - 状态码: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"返回 {data.get('total', 0)} 篇文章")
                for article in data.get('items', []):
                    print(f"\n文章: {article['title']}")
                    print(f"  - ID: {article['id']}")
                    print(f"  - Slug: {article['slug']}")
                    print(f"  - 已发布: {article.get('is_published', 'N/A')}")
                    print(f"  - 有作者: {'author' in article}")
                    print(f"  - 有内容: {'content' in article}")
                    if 'author' in article:
                        print(f"  - 作者: {article['author'].get('username', 'N/A')}")
                    if 'content' in article:
                        print(f"  - 内容长度: {len(article['content'])} 字符")
            else:
                print(f"  错误: {response.text}")
        except Exception as e:
            print(f"  请求失败: {e}")

if __name__ == "__main__":
    asyncio.run(test_api())
