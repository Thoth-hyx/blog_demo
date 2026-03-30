from .auth import router as auth_router
from .users import router as users_router
from .categories import router as categories_router
from .tags import router as tags_router
from .articles import router as articles_router
from .stats import router as stats_router

__all__ = [
    "auth_router",
    "users_router",
    "categories_router",
    "tags_router",
    "articles_router",
    "stats_router",
]
