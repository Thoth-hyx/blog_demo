from datetime import datetime
from typing import Optional, List, Generic, TypeVar
from pydantic import BaseModel, EmailStr, ConfigDict

T = TypeVar('T')


class UserBase(BaseModel):
    username: str
    email: EmailStr
    name: Optional[str] = None
    bio: Optional[str] = None


class UserCreate(UserBase):
    password: str


class UserLogin(BaseModel):
    username: str
    password: str


class UserResponse(UserBase):
    id: int
    avatar: Optional[str] = None
    is_admin: bool = False
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class UserUpdate(BaseModel):
    name: Optional[str] = None
    avatar: Optional[str] = None
    bio: Optional[str] = None


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class LoginResponse(BaseModel):
    access_token: str
    user: UserResponse


class TokenData(BaseModel):
    user_id: Optional[int] = None


class CategoryBase(BaseModel):
    name: str
    slug: str
    description: Optional[str] = None
    color: str = "#3B82F6"
    icon: str = "Code"


class CategoryCreate(CategoryBase):
    pass


class CategoryResponse(CategoryBase):
    id: int
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class TagBase(BaseModel):
    name: str
    slug: str
    color: str = "#3B82F6"


class TagCreate(TagBase):
    pass


class TagResponse(TagBase):
    id: int
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class ArticleBase(BaseModel):
    title: str
    slug: str
    excerpt: Optional[str] = None
    content: str
    cover_image: Optional[str] = None
    category_id: int
    reading_time: int = 5
    featured: bool = False
    is_published: bool = True


class ArticleCreate(ArticleBase):
    tag_ids: List[int] = []


class ArticleUpdate(BaseModel):
    title: Optional[str] = None
    slug: Optional[str] = None
    excerpt: Optional[str] = None
    content: Optional[str] = None
    cover_image: Optional[str] = None
    category_id: Optional[int] = None
    reading_time: Optional[int] = None
    featured: Optional[bool] = None
    is_published: Optional[bool] = None
    tag_ids: Optional[List[int]] = None


class ArticleResponse(ArticleBase):
    id: int
    author: UserResponse
    category: CategoryResponse
    tags: List[TagResponse] = []
    views: int = 0
    likes: int = 0
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class ArticleListResponse(BaseModel):
    id: int
    title: str
    slug: str
    excerpt: Optional[str] = None
    content: Optional[str] = None
    cover_image: Optional[str] = None
    author: UserResponse
    category: CategoryResponse
    tags: List[TagResponse] = []
    views: int = 0
    likes: int = 0
    reading_time: int = 5
    featured: bool = False
    is_published: bool = True
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class CommentBase(BaseModel):
    content: str


class CommentCreate(CommentBase):
    article_id: int
    parent_id: Optional[int] = None


class CommentResponse(CommentBase):
    id: int
    article_id: int
    user: UserResponse
    parent_id: Optional[int] = None
    is_approved: bool = True
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class PaginatedResponse(BaseModel, Generic[T]):
    items: List[T]
    total: int
    page: int
    page_size: int
    total_pages: int


class StatsResponse(BaseModel):
    total_articles: int
    total_views: int
    total_likes: int
    total_categories: int
    total_tags: int
    total_visitors: int
