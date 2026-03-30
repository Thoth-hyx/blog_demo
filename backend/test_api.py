import asyncio
import sys
sys.path.insert(0, '.')

from sqlalchemy import select
from app.database import AsyncSessionLocal
from app.models import Article, Category, User
from sqlalchemy.orm import selectinload


async def test_articles():
    async with AsyncSessionLocal() as db:
        query = select(Article).options(
            selectinload(Article.author),
            selectinload(Article.category),
            selectinload(Article.tags)
        ).where(Article.is_published == True)
        
        result = await db.execute(query)
        articles = result.scalars().all()
        
        print(f"找到 {len(articles)} 篇已发布文章:")
        for article in articles:
            print(f"  - ID: {article.id}")
            print(f"    标题: {article.title}")
            print(f"    Slug: {article.slug}")
            print(f"    作者: {article.author.username if article.author else 'None'}")
            print(f"    分类: {article.category.name if article.category else 'None'}")
            print(f"    已发布: {article.is_published}")
            print()


async def test_categories():
    async with AsyncSessionLocal() as db:
        result = await db.execute(select(Category))
        categories = result.scalars().all()
        
        print(f"找到 {len(categories)} 个分类:")
        for cat in categories:
            print(f"  - ID: {cat.id}, 名称: {cat.name}, Slug: {cat.slug}")


async def main():
    print("=== 测试数据库查询 ===\n")
    await test_categories()
    print()
    await test_articles()


if __name__ == "__main__":
    asyncio.run(main())
