import asyncio
from app.database import engine, init_db
from app.models import Base, User, Category, Tag
from app.auth import get_password_hash
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.ext.asyncio import async_sessionmaker

AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False)


async def create_initial_data():
    async with AsyncSessionLocal() as db:
        from sqlalchemy import select
        
        result = await db.execute(select(User))
        if result.scalar_one_or_none():
            print("Database already has data, skipping initialization.")
            return
        
        admin = User(
            username="admin",
            email="admin@tblog.com",
            hashed_password=get_password_hash("admin123"),
            name="Admin User",
            bio="Full-stack developer and tech enthusiast",
            avatar="https://images.unsplash.com/photo-1472099645785-5658abf4ff4e?w=100&h=100&fit=crop",
            is_admin=True,
            is_active=True
        )
        db.add(admin)
        await db.flush()
        
        categories_data = [
            {"name": "技术", "slug": "tech", "description": "技术相关文章", "color": "#3B82F6", "icon": "Code"},
            {"name": "生活", "slug": "life", "description": "生活随笔", "color": "#10B981", "icon": "Heart"},
            {"name": "教程", "slug": "tutorial", "description": "技术教程", "color": "#F59E0B", "icon": "Book"},
            {"name": "随笔", "slug": "essay", "description": "随笔杂谈", "color": "#8B5CF6", "icon": "Pen"},
        ]
        
        for cat_data in categories_data:
            cat = Category(**cat_data)
            db.add(cat)
        await db.flush()
        
        tags_data = [
            {"name": "Vue", "slug": "vue", "color": "#42B883"},
            {"name": "React", "slug": "react", "color": "#61DAFB"},
            {"name": "Python", "slug": "python", "color": "#3776AB"},
            {"name": "TypeScript", "slug": "typescript", "color": "#3178C6"},
            {"name": "JavaScript", "slug": "javascript", "color": "#F7DF1E"},
            {"name": "FastAPI", "slug": "fastapi", "color": "#009688"},
        ]
        
        for tag_data in tags_data:
            tag = Tag(**tag_data)
            db.add(tag)
        
        await db.commit()
        print("Initial data created successfully!")
        print("Admin user: admin / admin123")


async def main():
    await init_db()
    await create_initial_data()


if __name__ == "__main__":
    asyncio.run(main())
