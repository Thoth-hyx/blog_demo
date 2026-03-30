from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey, Table
from sqlalchemy.orm import relationship, DeclarativeBase
from sqlalchemy.ext.asyncio import AsyncAttrs


class Base(AsyncAttrs, DeclarativeBase):
    pass


article_tag = Table(
    'article_tag',
    Base.metadata,
    Column('article_id', Integer, ForeignKey('articles.id', ondelete='CASCADE'), primary_key=True),
    Column('tag_id', Integer, ForeignKey('tags.id', ondelete='CASCADE'), primary_key=True)
)


class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    name = Column(String(100))
    avatar = Column(String(500))
    bio = Column(Text)
    is_admin = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    articles = relationship("Article", back_populates="author")
    
    @property
    def social(self) -> dict:
        return {
            "github": getattr(self, '_github', None),
            "twitter": getattr(self, '_twitter', None),
            "linkedin": getattr(self, '_linkedin', None),
            "email": self.email,
            "website": getattr(self, '_website', None),
        }


class Category(Base):
    __tablename__ = 'categories'
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, nullable=False)
    slug = Column(String(50), unique=True, index=True, nullable=False)
    description = Column(String(200))
    color = Column(String(20), default='#3B82F6')
    icon = Column(String(50), default='Code')
    created_at = Column(DateTime, default=datetime.utcnow)
    
    articles = relationship("Article", back_populates="category")


class Tag(Base):
    __tablename__ = 'tags'
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, nullable=False)
    slug = Column(String(50), unique=True, index=True, nullable=False)
    color = Column(String(20), default='#3B82F6')
    created_at = Column(DateTime, default=datetime.utcnow)
    
    articles = relationship("Article", secondary=article_tag, back_populates="tags")


class Article(Base):
    __tablename__ = 'articles'
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    slug = Column(String(200), unique=True, index=True, nullable=False)
    excerpt = Column(String(500))
    content = Column(Text, nullable=False)
    cover_image = Column(String(500))
    author_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    category_id = Column(Integer, ForeignKey('categories.id'), nullable=False)
    reading_time = Column(Integer, default=5)
    views = Column(Integer, default=0)
    likes = Column(Integer, default=0)
    featured = Column(Boolean, default=False)
    is_published = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    author = relationship("User", back_populates="articles")
    category = relationship("Category", back_populates="articles")
    tags = relationship("Tag", secondary=article_tag, back_populates="articles")


class Comment(Base):
    __tablename__ = 'comments'
    
    id = Column(Integer, primary_key=True, index=True)
    content = Column(Text, nullable=False)
    article_id = Column(Integer, ForeignKey('articles.id', ondelete='CASCADE'), nullable=False)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    parent_id = Column(Integer, ForeignKey('comments.id'), nullable=True)
    is_approved = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    article = relationship("Article")
    user = relationship("User")
    replies = relationship("Comment", backref="parent", remote_side=[id])


class VisitorLog(Base):
    __tablename__ = 'visitor_logs'
    
    id = Column(Integer, primary_key=True, index=True)
    ip_address = Column(String(50))
    user_agent = Column(String(500))
    page_path = Column(String(200))
    referrer = Column(String(500))
    visited_at = Column(DateTime, default=datetime.utcnow, index=True)
