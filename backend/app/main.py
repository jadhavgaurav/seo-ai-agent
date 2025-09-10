# main.py

from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session

from .database import create_db_and_tables, get_db
from . import crud, models, schemas 
from .tasks import generate_outline_task

# This function call will connect to the database and create the tables
# based on the models defined in 'schemas.py'. We run this once at startup.
create_db_and_tables()

app = FastAPI(
    title="SEO AI AGENT",
    version="1.0.0",
    description="Backend services for the SEO AI AGENT platform."
)

@app.get("/", tags=["Root"])
async def read_root():
    """
    Root endpoint to verify the API is running.
    """
    return {"status": "ok", "message": "Welcome to the SEO AI AGENT API"}

@app.post("/projects/", response_model=models.ProjectCreateResponse, tags=["Projects"])
def create_new_project(
    project: models.ProjectCreate, db: Session = Depends(get_db)
):
    """
    Creates a new project and kicks off the asynchronous outline generation task.
    """
    # Create the project entry in the database first
    db_project = crud.create_project(db=db, project=project)
    
    # Trigger the background task with the new project's ID and keyword
    task = generate_outline_task.delay(db_project.id, db_project.keyword)
    
    # Return the created project data along with the task ID
    return models.ProjectCreateResponse(
        id=db_project.id,
        name=db_project.name,
        keyword=db_project.keyword,
        base_url=db_project.base_url,
        genre=db_project.genre,
        location=db_project.location,
        status=db_project.status,
        task_id=task.id
    )