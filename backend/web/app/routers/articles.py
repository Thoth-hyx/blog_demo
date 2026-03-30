from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_
from sqlalchemy.orm import selectinload
import logging

from app.database import get_db
from app.models import Article, Category, Tag, User, Comment
from app.schemas import (
    ArticleCreate, ArticleUpdate, ArticleResponse, ArticleListResponse, 
    PaginatedResponse
)
from app.auth import get_current_admin_user, get_optional_user
from app.services.file_manager import file_manager
from app.services.memory_manager import memory_monitored, get_cache, get_memory_monitor

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/articles", tags=["Articles"])

ARTICLES_CACHE_PREFIX = "articles:"
ARTICLE_DETAIL_CACHE_PREFIX = "article:"


def _invalidate_articles_cache():
    cache = get_cache()
    cache.invalidate_pattern(ARTICLES_CACHE_PREFIX)
    cache.invalidate_pattern(ARTICLE_DETAIL_CACHE_PREFIX)


@router.get("/", response_model=PaginatedResponse[ArticleListResponse])
@memory_monitored
async def get_articles(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    category: Optional[str] = None,
    tag: Optional[str] = None,
    featured: Optional[bool] = None,
    search: Optional[str] = None,
    include_unpublished: bool = False,
    db: AsyncSession = Depends(get_db)
):
    cache_key = f"{ARTICLES_CACHE_PREFIX}list:{page}:{page_size}:{category}:{tag}:{featured}:{search}:{include_unpublished}"
    cache = get_cache()
    
    cached_result = cache.get(cache_key)
    if cached_result:
        return cached_result
    
    query = select(Article).options(
        selectinload(Article.author),
        selectinload(Article.category),
        selectinload(Article.tags)
    )
    
    if not include_unpublished:
        query = query.where(Article.is_published == True)
    
    if category:
        query = query.join(Category).where(Category.slug == category)
    
    if tag:
        query = query.join(Article.tags).where(Tag.slug == tag)
    
    if featured is not None:
        query = query.where(Article.featured == featured)
    
    if search:
        search_term = f"%{search}%"
        query = query.where(
            or_(
                Article.title.ilike(search_term),
                Article.excerpt.ilike(search_term),
                Article.content.ilike(search_term)
            )
        )
    
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar()
    
    query = query.order_by(Article.created_at.desc())
    query = query.offset((page - 1) * page_size).limit(page_size)
    
    result = await db.execute(query)
    articles = result.scalars().all()
    
    response = PaginatedResponse(
        items=articles,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size
    )
    
    cache.set(cache_key, response)
    
    return response


@router.get("/featured", response_model=List[ArticleListResponse])
async def get_featured_articles(
    limit: int = Query(5, ge=1, le=20),
    db: AsyncSession = Depends(get_db)
):
    cache_key = f"{ARTICLES_CACHE_PREFIX}featured:{limit}"
    cache = get_cache()
    
    cached_result = cache.get(cache_key)
    if cached_result:
        return cached_result
    
    query = select(Article).options(
        selectinload(Article.author),
        selectinload(Article.category),
        selectinload(Article.tags)
    ).where(Article.featured == True, Article.is_published == True).order_by(Article.created_at.desc()).limit(limit)
    
    result = await db.execute(query)
    articles = result.scalars().all()
    
    cache.set(cache_key, list(articles))
    
    return articles


@router.get("/{article_id}", response_model=ArticleResponse)
async def get_article(article_id: int, db: AsyncSession = Depends(get_db)):
    cache_key = f"{ARTICLE_DETAIL_CACHE_PREFIX}{article_id}"
    cache = get_cache()
    
    cached_result = cache.get(cache_key)
    if cached_result:
        return cached_result
    
    query = select(Article).options(
        selectinload(Article.author),
        selectinload(Article.category),
        selectinload(Article.tags)
    ).where(Article.id == article_id)
    
    result = await db.execute(query)
    article = result.scalar_one_or_none()
    
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    
    article.views += 1
    await db.commit()
    
    cache.set(cache_key, article)
    
    return article


@router.get("/slug/{slug}", response_model=ArticleResponse)
async def get_article_by_slug(slug: str, db: AsyncSession = Depends(get_db)):
    cache_key = f"{ARTICLE_DETAIL_CACHE_PREFIX}slug:{slug}"
    cache = get_cache()
    
    cached_result = cache.get(cache_key)
    if cached_result:
        return cached_result
    
    query = select(Article).options(
        selectinload(Article.author),
        selectinload(Article.category),
        selectinload(Article.tags)
    ).where(Article.slug == slug)
    
    result = await db.execute(query)
    article = result.scalar_one_or_none()
    
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    
    article.views += 1
    await db.commit()
    
    cache.set(cache_key, article)
    
    return article


@router.post("/", response_model=ArticleResponse, status_code=status.HTTP_201_CREATED)
@memory_monitored
async def create_article(
    article_data: ArticleCreate,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    result = await db.execute(select(Article).where(Article.slug == article_data.slug))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Article with this slug already exists")
    
    result = await db.execute(select(Category).where(Category.id == article_data.category_id))
    category = result.scalar_one_or_none()
    if not category:
        raise HTTPException(status_code=400, detail="Category not found")
    
    tags = []
    if article_data.tag_ids:
        result = await db.execute(select(Tag).where(Tag.id.in_(article_data.tag_ids)))
        tags = list(result.scalars().all())
    
    article = Article(
        title=article_data.title,
        slug=article_data.slug,
        excerpt=article_data.excerpt,
        content=article_data.content,
        cover_image=article_data.cover_image,
        author_id=current_user.id,
        category_id=article_data.category_id,
        reading_time=article_data.reading_time,
        featured=article_data.featured,
        is_published=article_data.is_published,
        tags=tags
    )
    
    db.add(article)
    await db.commit()
    await db.refresh(article)
    
    _invalidate_articles_cache()
    
    query = select(Article).options(
        selectinload(Article.author),
        selectinload(Article.category),
        selectinload(Article.tags)
    ).where(Article.id == article.id)
    result = await db.execute(query)
    return result.scalar_one()


@router.put("/{article_id}", response_model=ArticleResponse)
@memory_monitored
async def update_article(
    article_id: int,
    article_data: ArticleUpdate,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_admin_user)
):
    query = select(Article).options(
        selectinload(Article.author),
        selectinload(Article.category),
        selectinload(Article.tags)
    ).where(Article.id == article_id)
    
    result = await db.execute(query)
    article = result.scalar_one_or_none()
    
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    
    old_cover_image = article.cover_image
    update_data = article_data.model_dump(exclude_unset=True)
    
    new_cover_image = update_data.get('cover_image')
    
    if new_cover_image and old_cover_image and new_cover_image != old_cover_image:
        background_tasks.add_task(
            file_manager.update_cover_image,
            old_cover_image,
            new_cover_image
        )
        logger.info(f"Scheduled cover image cleanup for article {article_id}: {old_cover_image} -> {new_cover_image}")
    
    if "tag_ids" in update_data:
        tag_ids = update_data.pop("tag_ids")
        if tag_ids is not None:
            result = await db.execute(select(Tag).where(Tag.id.in_(tag_ids)))
            article.tags = list(result.scalars().all())
    
    for field, value in update_data.items():
        setattr(article, field, value)
    
    await db.commit()
    await db.refresh(article)
    
    _invalidate_articles_cache()
    
    query = select(Article).options(
        selectinload(Article.author),
        selectinload(Article.category),
        selectinload(Article.tags)
    ).where(Article.id == article.id)
    result = await db.execute(query)
    return result.scalar_one()


@router.delete("/{article_id}", status_code=status.HTTP_204_NO_CONTENT)
@memory_monitored
async def delete_article(
    article_id: int,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_admin_user)
):
    result = await db.execute(
        select(Article).where(Article.id == article_id)
    )
    article = result.scalar_one_or_none()
    
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    
    cover_image = article.cover_image
    
    comment_result = await db.execute(
        select(Comment).where(Comment.article_id == article_id)
    )
    comments = comment_result.scalars().all()
    for comment in comments:
        await db.delete(comment)
    logger.info(f"Deleted {len(comments)} comments for article {article_id}")
    
    await db.delete(article)
    await db.commit()
    
    if cover_image:
        background_tasks.add_task(
            file_manager.delete_file,
            cover_image
        )
        logger.info(f"Scheduled cover image deletion for article {article_id}: {cover_image}")
    
    _invalidate_articles_cache()


@router.post("/{article_id}/like")
async def like_article(
    article_id: int,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(Article).where(Article.id == article_id))
    article = result.scalar_one_or_none()
    
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    
    article.likes += 1
    await db.commit()
    
    _invalidate_articles_cache()
    
    return {"likes": article.likes}


@router.get("/{article_id}/related", response_model=List[ArticleListResponse])
async def get_related_articles(
    article_id: int,
    limit: int = Query(3, ge=1, le=10),
    db: AsyncSession = Depends(get_db)
):
    cache_key = f"{ARTICLES_CACHE_PREFIX}related:{article_id}:{limit}"
    cache = get_cache()
    
    cached_result = cache.get(cache_key)
    if cached_result:
        return cached_result
    
    query = select(Article).options(
        selectinload(Article.category),
        selectinload(Article.tags)
    ).where(Article.id == article_id)
    
    result = await db.execute(query)
    article = result.scalar_one_or_none()
    
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    
    query = select(Article).options(
        selectinload(Article.author),
        selectinload(Article.category),
        selectinload(Article.tags)
    ).where(
        Article.id != article_id,
        Article.is_published == True
    ).order_by(Article.created_at.desc()).limit(limit)
    
    result = await db.execute(query)
    articles = result.scalars().all()
    
    cache.set(cache_key, list(articles))
    
    return articles
