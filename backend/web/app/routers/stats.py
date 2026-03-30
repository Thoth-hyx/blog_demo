from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.database import get_db
from app.models import Article, Category, Tag, VisitorLog, User
from app.schemas import StatsResponse
from app.auth import get_current_admin_user

router = APIRouter(prefix="/stats", tags=["Statistics"])


@router.get("/", response_model=StatsResponse)
async def get_stats(db: AsyncSession = Depends(get_db)):
    total_articles = await db.execute(select(func.count(Article.id)).where(Article.is_published == True))
    total_views = await db.execute(select(func.sum(Article.views)))
    total_likes = await db.execute(select(func.sum(Article.likes)))
    total_categories = await db.execute(select(func.count(Category.id)))
    total_tags = await db.execute(select(func.count(Tag.id)))
    total_visitors = await db.execute(select(func.count(VisitorLog.id)))
    
    return StatsResponse(
        total_articles=total_articles.scalar() or 0,
        total_views=total_views.scalar() or 0,
        total_likes=total_likes.scalar() or 0,
        total_categories=total_categories.scalar() or 0,
        total_tags=total_tags.scalar() or 0,
        total_visitors=total_visitors.scalar() or 0
    )


@router.get("/admin", response_model=StatsResponse)
async def get_admin_stats(
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_admin_user)
):
    total_articles = await db.execute(select(func.count(Article.id)))
    total_views = await db.execute(select(func.sum(Article.views)))
    total_likes = await db.execute(select(func.sum(Article.likes)))
    total_categories = await db.execute(select(func.count(Category.id)))
    total_tags = await db.execute(select(func.count(Tag.id)))
    total_visitors = await db.execute(select(func.count(VisitorLog.id)))
    
    return StatsResponse(
        total_articles=total_articles.scalar() or 0,
        total_views=total_views.scalar() or 0,
        total_likes=total_likes.scalar() or 0,
        total_categories=total_categories.scalar() or 0,
        total_tags=total_tags.scalar() or 0,
        total_visitors=total_visitors.scalar() or 0
    )
