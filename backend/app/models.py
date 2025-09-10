# models.py

from pydantic import BaseModel
from typing import Optional
from .schemas import ProjectStatus

# Pydantic models are for data validation and API schemas, not DB tables.

class ProjectBase(BaseModel):
    """Base model with common attributes."""
    name: str
    keyword: str
    base_url: str
    genre: Optional[str] = None
    location: str = "India"

class ProjectCreate(ProjectBase):
    """Model used when creating a new project via the API."""
    pass

class Project(ProjectBase):
    """Model used when reading/returning a project from the API."""
    id: int
    status: ProjectStatus

    class Config:
        # This allows Pydantic to read data from ORM objects
        from_attributes = True

class ProjectCreateResponse(Project):
    """Model for the response after creating a project."""
    task_id: str