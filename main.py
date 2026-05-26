from fastapi import FastAPI, HTTPException, Depends, status, Query
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from typing import Optional
import logging

from database import get_db, init_db
from schemas import (
    ProjectCreate, ProjectUpdate, ProjectResponse, ProjectListItemResponse,
    PlaceCreate, PlaceUpdate, PlaceResponse, PaginatedResponse, ErrorResponse
)
from crud import ProjectCRUD, PlaceCRUD
from auth import verify_credentials

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI application
app = FastAPI(
    title="Travel Planner API",
    description="RESTful API for managing travel projects and places",
    version="1.0.0"
)


@app.on_event("startup")
async def startup_event():
    """Initialize database on startup"""
    init_db()
    logger.info("Database initialized")


@app.get("/", tags=["Health"])
async def root():
    """Root endpoint - API health check"""
    return {
        "status": "running",
        "message": "Travel Planner API",
        "version": "1.0.0"
    }


@app.post(
    "/projects",
    response_model=ProjectResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Projects"],
    summary="Create a new project",
    responses={
        400: {"model": ErrorResponse, "description": "Invalid data or business logic error"},
        401: {"description": "Unauthorized"}
    }
)
async def create_project(
    project_data: ProjectCreate,
    db: Session = Depends(get_db),
    username: str = Depends(verify_credentials)
) -> ProjectResponse:
    """
    Create a new travel project.
    
    """
    logger.info(f"Creating project by user {username}: {project_data.name}")
    
    db_project, error = ProjectCRUD.create_project(db, project_data)
    
    if error:
        logger.error(f"Error creating project: {error}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )
    
    return ProjectResponse(
        id=db_project.id,
        name=db_project.name,
        description=db_project.description,
        start_date=db_project.start_date,
        completed=db_project.completed,
        places=[
            PlaceResponse(
                id=p.id,
                project_id=p.project_id,
                external_id=p.external_id,
                title=p.title,
                image_url=p.image_url,
                visited=p.visited,
                notes=p.notes,
                created_at=p.created_at,
                updated_at=p.updated_at
            )
            for p in db_project.places
        ],
        created_at=db_project.created_at,
        updated_at=db_project.updated_at
    )


@app.get(
    "/projects",
    response_model=PaginatedResponse,
    tags=["Projects"],
    summary="Get all projects with pagination",
    responses={
        401: {"description": "Unauthorized"}
    }
)
async def list_projects(
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
    username: str = Depends(verify_credentials)
) -> PaginatedResponse:
    """
    Get all projects with pagination support.

    """
    logger.info(f"Listing projects for user {username}, limit={limit}, offset={offset}")
    
    projects, total = ProjectCRUD.get_projects(db, limit=limit, offset=offset)
    
    items = [
        ProjectListItemResponse(
            id=p.id,
            name=p.name,
            description=p.description,
            start_date=p.start_date,
            completed=p.completed,
            places_count=len(p.places),
            created_at=p.created_at,
            updated_at=p.updated_at
        )
        for p in projects
    ]
    
    return PaginatedResponse(
        items=items,
        total=total,
        limit=limit,
        offset=offset,
        has_more=(offset + limit) < total
    )


@app.get(
    "/projects/{project_id}",
    response_model=ProjectResponse,
    tags=["Projects"],
    summary="Get a specific project",
    responses={
        401: {"description": "Unauthorized"},
        404: {"model": ErrorResponse, "description": "Project not found"}
    }
)
async def get_project(
    project_id: int,
    db: Session = Depends(get_db),
    username: str = Depends(verify_credentials)
) -> ProjectResponse:
    """Get a specific project by ID with all its places"""
    logger.info(f"Getting project {project_id} for user {username}")
    
    db_project = ProjectCRUD.get_project(db, project_id)
    
    if not db_project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Project with id {project_id} not found"
        )
    
    return ProjectResponse(
        id=db_project.id,
        name=db_project.name,
        description=db_project.description,
        start_date=db_project.start_date,
        completed=db_project.completed,
        places=[
            PlaceResponse(
                id=p.id,
                project_id=p.project_id,
                external_id=p.external_id,
                title=p.title,
                image_url=p.image_url,
                visited=p.visited,
                notes=p.notes,
                created_at=p.created_at,
                updated_at=p.updated_at
            )
            for p in db_project.places
        ],
        created_at=db_project.created_at,
        updated_at=db_project.updated_at
    )


@app.put(
    "/projects/{project_id}",
    response_model=ProjectResponse,
    tags=["Projects"],
    summary="Update a project",
    responses={
        400: {"model": ErrorResponse, "description": "Invalid data"},
        401: {"description": "Unauthorized"},
        404: {"model": ErrorResponse, "description": "Project not found"}
    }
)
async def update_project(
    project_id: int,
    project_data: ProjectUpdate,
    db: Session = Depends(get_db),
    username: str = Depends(verify_credentials)
) -> ProjectResponse:
    """Update a project's name, description, or start_date"""
    logger.info(f"Updating project {project_id} by user {username}")
    
    db_project, error = ProjectCRUD.update_project(db, project_id, project_data)
    
    if error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=error
        )
    
    return ProjectResponse(
        id=db_project.id,
        name=db_project.name,
        description=db_project.description,
        start_date=db_project.start_date,
        completed=db_project.completed,
        places=[
            PlaceResponse(
                id=p.id,
                project_id=p.project_id,
                external_id=p.external_id,
                title=p.title,
                image_url=p.image_url,
                visited=p.visited,
                notes=p.notes,
                created_at=p.created_at,
                updated_at=p.updated_at
            )
            for p in db_project.places
        ],
        created_at=db_project.created_at,
        updated_at=db_project.updated_at
    )


@app.delete(
    "/projects/{project_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Projects"],
    summary="Delete a project",
    responses={
        400: {"model": ErrorResponse, "description": "Cannot delete project with visited places"},
        401: {"description": "Unauthorized"},
        404: {"model": ErrorResponse, "description": "Project not found"}
    }
)
async def delete_project(
    project_id: int,
    db: Session = Depends(get_db),
    username: str = Depends(verify_credentials)
):
    """
    Delete a project.
    
    """
    logger.info(f"Deleting project {project_id} by user {username}")
    
    success, error = ProjectCRUD.delete_project(db, project_id)
    
    if not success:
        if "not found" in error.lower():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=error
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=error
            )


@app.post(
    "/projects/{project_id}/places",
    response_model=PlaceResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Places"],
    summary="Add a place to a project",
    responses={
        400: {"model": ErrorResponse, "description": "Invalid data or business logic error"},
        401: {"description": "Unauthorized"},
        404: {"model": ErrorResponse, "description": "Project not found"}
    }
)
async def add_place(
    project_id: int,
    place_data: PlaceCreate,
    db: Session = Depends(get_db),
    username: str = Depends(verify_credentials)
) -> PlaceResponse:
    """
    Add a place to a project.
    
    """
    logger.info(f"Adding place to project {project_id} by user {username}")
    
    db_place, error = PlaceCRUD.add_place_to_project(db, project_id, place_data)
    
    if error:
        if "not found" in error.lower() and "Project" in error:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=error
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=error
            )
    
    return PlaceResponse(
        id=db_place.id,
        project_id=db_place.project_id,
        external_id=db_place.external_id,
        title=db_place.title,
        image_url=db_place.image_url,
        visited=db_place.visited,
        notes=db_place.notes,
        created_at=db_place.created_at,
        updated_at=db_place.updated_at
    )


@app.get(
    "/projects/{project_id}/places",
    tags=["Places"],
    summary="Get all places in a project",
    responses={
        401: {"description": "Unauthorized"},
        404: {"model": ErrorResponse, "description": "Project not found"}
    }
)
async def list_places(
    project_id: int,
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
    username: str = Depends(verify_credentials)
):
    """
    Get all places in a project with pagination.
    
    """
    logger.info(f"Listing places in project {project_id} for user {username}")
    
    places, total = PlaceCRUD.get_places(db, project_id, limit=limit, offset=offset)
    
    if not places and total == 0:
        db_project = ProjectCRUD.get_project(db, project_id)
        if not db_project:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Project with id {project_id} not found"
            )
    
    items = [
        PlaceResponse(
            id=p.id,
            project_id=p.project_id,
            external_id=p.external_id,
            title=p.title,
            image_url=p.image_url,
            visited=p.visited,
            notes=p.notes,
            created_at=p.created_at,
            updated_at=p.updated_at
        )
        for p in places
    ]
    
    return {
        "items": items,
        "total": total,
        "limit": limit,
        "offset": offset,
        "has_more": (offset + limit) < total
    }


@app.get(
    "/projects/{project_id}/places/{place_id}",
    response_model=PlaceResponse,
    tags=["Places"],
    summary="Get a specific place",
    responses={
        401: {"description": "Unauthorized"},
        404: {"model": ErrorResponse, "description": "Place or project not found"}
    }
)
async def get_place(
    project_id: int,
    place_id: int,
    db: Session = Depends(get_db),
    username: str = Depends(verify_credentials)
) -> PlaceResponse:
    """Get detailed information about a specific place in a project"""
    logger.info(f"Getting place {place_id} in project {project_id} for user {username}")
    
    db_place = PlaceCRUD.get_place(db, project_id, place_id)
    
    if not db_place:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Place with id {place_id} not found in project {project_id}"
        )
    
    return PlaceResponse(
        id=db_place.id,
        project_id=db_place.project_id,
        external_id=db_place.external_id,
        title=db_place.title,
        image_url=db_place.image_url,
        visited=db_place.visited,
        notes=db_place.notes,
        created_at=db_place.created_at,
        updated_at=db_place.updated_at
    )


@app.put(
    "/projects/{project_id}/places/{place_id}",
    response_model=PlaceResponse,
    tags=["Places"],
    summary="Update a place",
    responses={
        401: {"description": "Unauthorized"},
        404: {"model": ErrorResponse, "description": "Place or project not found"}
    }
)
async def update_place(
    project_id: int,
    place_id: int,
    place_data: PlaceUpdate,
    db: Session = Depends(get_db),
    username: str = Depends(verify_credentials)
) -> PlaceResponse:
    """Update a place's notes or mark it as visited/not visited"""
    logger.info(f"Updating place {place_id} in project {project_id} by user {username}")
    
    db_place, error = PlaceCRUD.update_place(db, project_id, place_id, place_data)
    
    if error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=error
        )
    
    return PlaceResponse(
        id=db_place.id,
        project_id=db_place.project_id,
        external_id=db_place.external_id,
        title=db_place.title,
        image_url=db_place.image_url,
        visited=db_place.visited,
        notes=db_place.notes,
        created_at=db_place.created_at,
        updated_at=db_place.updated_at
    )


@app.delete(
    "/projects/{project_id}/places/{place_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Places"],
    summary="Delete a place from a project",
    responses={
        401: {"description": "Unauthorized"},
        404: {"model": ErrorResponse, "description": "Place or project not found"}
    }
)
async def delete_place(
    project_id: int,
    place_id: int,
    db: Session = Depends(get_db),
    username: str = Depends(verify_credentials)
):
    """Delete a place from a project"""
    logger.info(f"Deleting place {place_id} from project {project_id} by user {username}")
    
    success, error = PlaceCRUD.delete_place(db, project_id, place_id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=error
        )


@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Custom HTTP exception handler"""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "detail": exc.detail,
            "status_code": exc.status_code
        },
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
