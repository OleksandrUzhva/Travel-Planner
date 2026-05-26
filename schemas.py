from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class PlaceBase(BaseModel):
    external_id: str = Field(..., min_length=1, max_length=255)
    notes: Optional[str] = None
    visited: Optional[bool] = False


class PlaceCreate(PlaceBase):
    pass


class PlaceUpdate(BaseModel):
    notes: Optional[str] = None
    visited: Optional[bool] = None


class PlaceResponse(PlaceBase):
    id: int
    project_id: int
    title: Optional[str] = None
    image_url: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ProjectBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    start_date: Optional[datetime] = None


class ProjectCreate(ProjectBase):
    places: Optional[List[PlaceCreate]] = None


class ProjectUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    start_date: Optional[datetime] = None


class ProjectResponse(ProjectBase):
    id: int
    completed: bool
    places: List[PlaceResponse]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ProjectListItemResponse(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    start_date: Optional[datetime] = None
    completed: bool
    places_count: int
    created_at: datetime
    updated_at: datetime


class ErrorResponse(BaseModel):
    detail: str
    error_code: Optional[str] = None


class PaginatedResponse(BaseModel):
    items: List[ProjectListItemResponse]
    total: int
    limit: int
    offset: int
    has_more: bool
