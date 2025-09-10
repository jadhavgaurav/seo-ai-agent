from sqlalchemy.orm import Session
from . import models, schemas

def create_project(db: Session, project: models.ProjectCreate) -> schemas.Project:
    """
    Creates a new project record in the database.
    """
    # The error is almost certainly a typo in one of these lines below.
    # We are replacing it with the correct version.
    db_project = schemas.Project(
        name=project.name,
        keyword=project.keyword,
        base_url=project.base_url,
        genre=project.genre,
        location=project.location
    )
    db.add(db_project)
    db.commit()
    db.refresh(db_project)
    return db_project

def update_project_status(db: Session, project_id: int, status: schemas.ProjectStatus) -> schemas.Project:
    """
    Updates the status of a project.

    Args:
        db: The database session.
        project_id: The ID of the project to update.
        status: The new status enum member.

    Returns:
        The updated project object.
    """
    db_project = db.query(schemas.Project).filter(schemas.Project.id == project_id).first()
    if db_project:
        db_project.status = status
        db.commit()
        db.refresh(db_project)
    return db_project

def create_article_for_project(db: Session, title: str, content: str, project_id: int) -> schemas.Article:
    """
    Creates a new article and associates it with a project.

    Args:
        db: The database session.
        title: The title of the new article.
        content: The content of the new article (e.g., the generated outline).
        project_id: The ID of the project this article belongs to.

    Returns:
        The newly created article object.
    """
    db_article = schemas.Article(
        title=title,
        content=content,
        project_id=project_id
    )
    db.add(db_article)
    db.commit()
    db.refresh(db_article)
    return db_article