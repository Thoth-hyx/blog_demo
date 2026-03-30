from fastapi import APIRouter, Depends
from typing import List

from app.auth import get_current_admin_user
from app.models import User
from app.services.memory_manager import get_memory_monitor, get_cache
from app.services.file_manager import file_manager

router = APIRouter(prefix="/monitoring", tags=["Monitoring"])


@router.get("/memory")
async def get_memory_stats(
    _: User = Depends(get_current_admin_user)
):
    monitor = get_memory_monitor()
    current = monitor.get_current_memory_usage()
    history = monitor.get_metrics_history(limit=50)
    alerts = monitor.get_alerts(limit=10)
    
    return {
        "current": {
            "rss_mb": round(current.rss_mb, 2),
            "vms_mb": round(current.vms_mb, 2),
            "percent": round(current.percent, 2),
            "available_mb": round(current.available_mb, 2)
        },
        "threshold_mb": monitor.threshold_mb,
        "alert_threshold_mb": monitor.alert_threshold_mb,
        "history": history,
        "alerts": alerts
    }


@router.get("/cache")
async def get_cache_stats(
    _: User = Depends(get_current_admin_user)
):
    cache = get_cache()
    stats = cache.get_stats()
    
    return {
        "cache_stats": stats
    }


@router.post("/cache/clear")
async def clear_cache(
    _: User = Depends(get_current_admin_user)
):
    cache = get_cache()
    cache.clear()
    
    return {"message": "Cache cleared successfully"}


@router.get("/files/operations")
async def get_file_operations(
    limit: int = 50,
    _: User = Depends(get_current_admin_user)
):
    operations = file_manager.get_operation_log(limit=limit)
    
    return {
        "operations": operations,
        "total": len(operations)
    }


@router.post("/files/cleanup-archives")
async def cleanup_archives(
    _: User = Depends(get_current_admin_user)
):
    result = file_manager.cleanup_expired_archives()
    
    return {
        "message": "Archive cleanup completed",
        "result": result
    }


@router.get("/system/health")
async def system_health():
    monitor = get_memory_monitor()
    memory_check = monitor.check_memory_threshold()
    cache = get_cache()
    cache_stats = cache.get_stats()
    
    return {
        "status": "healthy" if memory_check["within_threshold"] else "warning",
        "memory": {
            "current_mb": memory_check["current_mb"],
            "threshold_mb": memory_check["threshold_mb"],
            "within_threshold": memory_check["within_threshold"]
        },
        "cache": {
            "size": cache_stats["size"],
            "hit_rate_percent": cache_stats["hit_rate_percent"]
        }
    }
