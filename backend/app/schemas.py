# schemas.py

import enum
from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    ForeignKey,
    Enum,
    Text,
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from sqlalchemy.ext.declarative import declarative_base

# This is the base class which our ORM models will inherit
Base = declarative_base()

# Using standard Python enums for status fields for type safety
class ProjectStatus(str, enum.Enum):
    PENDING = "PENDING"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"

class ArticleStatus(str, enum.Enum):
    DRAFT = "DRAFT"
    PUBLISHED = "PUBLISHED"
    ARCHIVED = "ARCHIVED"

class Project(Base):
    """SQLAlchemy model for a single content project."""
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True, nullable=False)
    keyword = Column(String, index=True, nullable=False)
    base_url = Column(String, nullable=False) # Client's base URL for context
    genre = Column(String, nullable=True)     # e.g., "Blog Post", "Landing Page"
    location = Column(String, nullable=True, default="India")  # e.g., "Mumbai, India" for local SEO
    status = Column(Enum(ProjectStatus), default=ProjectStatus.PENDING, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    articles = relationship("Article", back_populates="project")

class Article(Base):
    """SQLAlchemy model for a single article within a project."""
    __tablename__ = "articles"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    content = Column(Text, nullable=True) # Text for potentially long content
    status = Column(Enum(ArticleStatus), default=ArticleStatus.DRAFT, nullable=False)

    # This is the foreign key linking back to the projects table
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # This completes the relationship definition
    project = relationship("Project", back_populates="articles")