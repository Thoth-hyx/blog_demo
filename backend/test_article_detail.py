import httpx
import asyncio
import json

async def test_api():
    base_url = "http://localhost:9000"
    
    async with httpx.AsyncClient() as client:
        print("=== 测试文章API完整响应 ===\n")
        
        try:
            response = await client.get(f"{base_url}/api/articles/")
            if response.status_code == 200:
                data = response.json()
                print(f"返回 {data.get('total', 0)} 篇文章\n")
                
                if data.get('items'):
                    article = data['items'][0]
                    print("第一篇文章完整数据:")
                    print(json.dumps(article, indent=2, ensure_ascii=False, default=str))
            else:
                print(f"  错误: {response.text}")
        except Exception as e:
            print(f"  请求失败: {e}")

if __name__ == "__main__":
    asyncio.run(test_api())
