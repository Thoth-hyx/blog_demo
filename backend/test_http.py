import httpx
import asyncio

async def test_api():
    base_url = "http://localhost:8080"
    
    async with httpx.AsyncClient() as client:
        print("=== 测试API接口 ===\n")
        
        try:
            response = await client.get(f"{base_url}/api/categories/")
            print(f"GET /api/categories/ - 状态码: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"  返回 {len(data)} 个分类")
                for cat in data:
                    print(f"    - {cat['name']}")
            else:
                print(f"  错误: {response.text}")
        except Exception as e:
            print(f"  请求失败: {e}")
        
        print()
        
        try:
            response = await client.get(f"{base_url}/api/articles/")
            print(f"GET /api/articles/ - 状态码: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"  返回 {data.get('total', 0)} 篇文章")
                for article in data.get('items', []):
                    print(f"    - {article['title']} (已发布: {article.get('is_published', 'N/A')})")
            else:
                print(f"  错误: {response.text}")
        except Exception as e:
            print(f"  请求失败: {e}")
        
        print()
        
        try:
            response = await client.get(f"{base_url}/api/stats/")
            print(f"GET /api/stats/ - 状态码: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"  统计数据: {data}")
            else:
                print(f"  错误: {response.text}")
        except Exception as e:
            print(f"  请求失败: {e}")

if __name__ == "__main__":
    asyncio.run(test_api())
