from sqlalchemy.orm import Session
from sqlalchemy import func
from models import Project, Place
from schemas import (
    ProjectCreate, ProjectUpdate, PlaceCreate, PlaceUpdate
)
from services import ExternalAPIService
from datetime import datetime
from typing import Optional, Tuple, List
import logging

logger = logging.getLogger(__name__)


class ProjectCRUD:
    """CRUD operations for Project model"""

    @staticmethod
    def create_project(
        db: Session,
        project_data: ProjectCreate,
    ) -> Tuple[Project, Optional[str]]:
        """
        Create a new project with optional places
        Returns tuple of (project, error_message)
        """
        db_project = Project(
            name=project_data.name,
            description=project_data.description,
            start_date=project_data.start_date
        )
        
        if project_data.places:
            if len(project_data.places) > 10:
                return None, "Maximum 10 places per project allowed"
            
            for place_data in project_data.places:
                exists, artwork_data = ExternalAPIService.validate_artwork_exists(
                    place_data.external_id
                )
                
                if not exists:
                    return None, f"Place with external_id '{place_data.external_id}' not found in external API"
                
                existing_place = next(
                    (p for p in db_project.places if p.external_id == place_data.external_id),
                    None
                )
                if existing_place:
                    return None, f"Place with external_id '{place_data.external_id}' already in project"
                
                artwork_info = ExternalAPIService.extract_artwork_info(artwork_data)

                place = Place(
                    external_id=place_data.external_id,
                    title=artwork_info.get("title"),
                    image_url=artwork_info.get("image_url"),
                    notes=place_data.notes,
                    visited=place_data.visited or False
                )
                db_project.places.append(place)
        
        db.add(db_project)
        db.commit()
        db.refresh(db_project)
        return db_project, None

    @staticmethod
    def get_project(db: Session, project_id: int) -> Optional[Project]:
        """Get a single project by ID"""
        return db.query(Project).filter(Project.id == project_id).first()

    @staticmethod
    def get_projects(
        db: Session,
        limit: int = 10,
        offset: int = 0
    ) -> Tuple[List[Project], int]:
        """
        Get all projects with pagination
        Returns tuple of (projects, total_count)
        """
        total = db.query(func.count(Project.id)).scalar()
        projects = db.query(Project).limit(limit).offset(offset).all()
        return projects, total

    @staticmethod
    def update_project(
        db: Session,
        project_id: int,
        project_data: ProjectUpdate
    ) -> Tuple[Optional[Project], Optional[str]]:
        """
        Update a project
        Returns tuple of (updated_project, error_message)
        """
        db_project = db.query(Project).filter(Project.id == project_id).first()
        
        if not db_project:
            return None, "Project not found"
        
        if project_data.name is not None:
            db_project.name = project_data.name
        if project_data.description is not None:
            db_project.description = project_data.description
        if project_data.start_date is not None:
            db_project.start_date = project_data.start_date
        
        db_project.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(db_project)
        return db_project, None

    @staticmethod
    def delete_project(db: Session, project_id: int) -> Tuple[bool, Optional[str]]:
        """
        Delete a project (only if no places are visited)
        Returns tuple of (success, error_message)
        """
        db_project = db.query(Project).filter(Project.id == project_id).first()
        
        if not db_project:
            return False, "Project not found"
        
        visited_places = [p for p in db_project.places if p.visited]
        if visited_places:
            return False, "Cannot delete project with visited places"
        
        db.delete(db_project)
        db.commit()
        return True, None

    @staticmethod
    def update_project_completion_status(db: Session, project_id: int) -> Optional[Project]:
        """Update project completion status based on places"""
        db_project = db.query(Project).filter(Project.id == project_id).first()
        
        if db_project:
            db_project.check_completion_status()
            db.commit()
            db.refresh(db_project)
        
        return db_project


class PlaceCRUD:
    """CRUD operations for Place model"""

    @staticmethod
    def add_place_to_project(
        db: Session,
        project_id: int,
        place_data: PlaceCreate
    ) -> Tuple[Optional[Place], Optional[str]]:
        """
        Add a place to a project
        Returns tuple of (place, error_message)
        """
        db_project = db.query(Project).filter(Project.id == project_id).first()
        if not db_project:
            return None, "Project not found"
        
        if len(db_project.places) >= 10:
            return None, "Maximum 10 places per project reached"
        
        existing_place = db.query(Place).filter(
            Place.project_id == project_id,
            Place.external_id == place_data.external_id
        ).first()
        
        if existing_place:
            return None, f"Place with external_id '{place_data.external_id}' already in project"
        
        exists, artwork_data = ExternalAPIService.validate_artwork_exists(
            place_data.external_id
        )
        
        if not exists:
            return None, f"Place with external_id '{place_data.external_id}' not found in external API"
        
        artwork_info = ExternalAPIService.extract_artwork_info(artwork_data)
        
        db_place = Place(
            project_id=project_id,
            external_id=place_data.external_id,
            title=artwork_info.get("title"),
            image_url=artwork_info.get("image_url"),
            notes=place_data.notes,
            visited=place_data.visited or False
        )
        
        db.add(db_place)
        db.commit()
        db.refresh(db_place)
        
        ProjectCRUD.update_project_completion_status(db, project_id)
        
        return db_place, None

    @staticmethod
    def get_place(db: Session, project_id: int, place_id: int) -> Optional[Place]:
        """Get a single place by ID (must belong to the project)"""
        return db.query(Place).filter(
            Place.id == place_id,
            Place.project_id == project_id
        ).first()

    @staticmethod
    def get_places(
        db: Session,
        project_id: int,
        limit: int = 10,
        offset: int = 0
    ) -> Tuple[List[Place], int]:
        """
        Get all places in a project with pagination
        Returns tuple of (places, total_count)
        """
        db_project = db.query(Project).filter(Project.id == project_id).first()
        if not db_project:
            return [], 0
        
        total = db.query(func.count(Place.id)).filter(
            Place.project_id == project_id
        ).scalar()
        
        places = db.query(Place).filter(
            Place.project_id == project_id
        ).limit(limit).offset(offset).all()
        
        return places, total

    @staticmethod
    def update_place(
        db: Session,
        project_id: int,
        place_id: int,
        place_data: PlaceUpdate
    ) -> Tuple[Optional[Place], Optional[str]]:
        """
        Update a place in a project
        Returns tuple of (updated_place, error_message)
        """
        db_place = db.query(Place).filter(
            Place.id == place_id,
            Place.project_id == project_id
        ).first()
        
        if not db_place:
            return None, "Place not found"
        
        if place_data.notes is not None:
            db_place.notes = place_data.notes
        if place_data.visited is not None:
            db_place.visited = place_data.visited
        
        db_place.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(db_place)
        
        if place_data.visited is not None:
            ProjectCRUD.update_project_completion_status(db, project_id)
        
        return db_place, None

    @staticmethod
    def delete_place(db: Session, project_id: int, place_id: int) -> Tuple[bool, Optional[str]]:
        """
        Delete a place from a project
        Returns tuple of (success, error_message)
        """
        db_place = db.query(Place).filter(
            Place.id == place_id,
            Place.project_id == project_id
        ).first()
        
        if not db_place:
            return False, "Place not found"
        
        db.delete(db_place)
        db.commit()
        
        ProjectCRUD.update_project_completion_status(db, project_id)
        
        return True, None
