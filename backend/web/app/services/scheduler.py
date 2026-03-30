import asyncio
import logging
from datetime import datetime
from typing import Optional
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import AsyncSessionLocal
from app.models import Article, User
from app.services.file_manager import file_manager, FileManager
from app.services.memory_manager import get_memory_monitor, get_cache, optimized_gc

logger = logging.getLogger(__name__)


class SchedulerService:
    def __init__(self):
        self._running = False
        self._tasks: list[asyncio.Task] = []
    
    async def start(self):
        if self._running:
            logger.warning("Scheduler already running")
            return
        
        self._running = True
        logger.info("Starting scheduler service...")
        
        self._tasks = [
            asyncio.create_task(self._cleanup_archives_task()),
            asyncio.create_task(self._cleanup_orphaned_files_task()),
            asyncio.create_task(self._memory_check_task()),
            asyncio.create_task(self._cache_cleanup_task()),
        ]
        
        logger.info(f"Scheduler started with {len(self._tasks)} tasks")
    
    async def stop(self):
        if not self._running:
            return
        
        self._running = False
        logger.info("Stopping scheduler service...")
        
        for task in self._tasks:
            task.cancel()
            try:
                await task
            except asyncio.CancelledError:
                pass
        
        self._tasks.clear()
        logger.info("Scheduler stopped")
    
    async def _cleanup_archives_task(self):
        while self._running:
            try:
                await asyncio.sleep(3600)
                
                logger.info("Running archive cleanup task...")
                result = file_manager.cleanup_expired_archives()
                logger.info(f"Archive cleanup completed: {result}")
                
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error in archive cleanup task: {e}")
    
    async def _cleanup_orphaned_files_task(self):
        while self._running:
            try:
                await asyncio.sleep(86400)
                
                logger.info("Running orphaned files cleanup task...")
                result = await self._cleanup_orphaned_files()
                logger.info(f"Orphaned files cleanup completed: {result}")
                
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error in orphaned files cleanup task: {e}")
    
    async def _memory_check_task(self):
        while self._running:
            try:
                await asyncio.sleep(300)
                
                monitor = get_memory_monitor()
                result = monitor.check_memory_threshold()
                
                if not result["within_threshold"]:
                    optimized_gc()
                    
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error in memory check task: {e}")
    
    async def _cache_cleanup_task(self):
        while self._running:
            try:
                await asyncio.sleep(600)
                
                cache = get_cache()
                stats = cache.get_stats()
                
                if stats["hit_rate_percent"] < 20 and stats["misses"] > 100:
                    logger.info(f"Low cache hit rate ({stats['hit_rate_percent']}%), considering cache optimization")
                
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error in cache cleanup task: {e}")
    
    async def _cleanup_orphaned_files(self) -> dict:
        result = {
            "total_files": 0,
            "referenced_files": 0,
            "orphaned_files": 0,
            "deleted_files": 0,
            "errors": []
        }
        
        try:
            async with AsyncSessionLocal() as db:
                articles_query = select(Article.cover_image).where(Article.cover_image.isnot(None))
                articles_result = await db.execute(articles_query)
                article_covers = {row[0] for row in articles_result.fetchall() if row[0]}
                
                users_query = select(User.avatar).where(User.avatar.isnot(None))
                users_result = await db.execute(users_query)
                user_avatars = {row[0] for row in users_result.fetchall() if row[0]}
                
                referenced_files = article_covers | user_avatars
                
                orphaned = file_manager.get_orphaned_files(referenced_files)
                result["total_files"] = len(list(file_manager.upload_dir.glob("*")))
                result["referenced_files"] = len(referenced_files)
                result["orphaned_files"] = len(orphaned)
                
                for filename in orphaned:
                    try:
                        delete_result = file_manager.delete_file(filename, skip_archive=True)
                        if delete_result.result.value == "success":
                            result["deleted_files"] += 1
                    except Exception as e:
                        result["errors"].append(f"Failed to delete {filename}: {e}")
                        
        except Exception as e:
            result["errors"].append(f"Database error: {e}")
            logger.error(f"Error in orphaned files cleanup: {e}")
        
        return result


scheduler = SchedulerService()
