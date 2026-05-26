from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base


class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    description = Column(Text, nullable=True)
    start_date = Column(DateTime, nullable=True)
    completed = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    places = relationship("Place", back_populates="project", cascade="all, delete-orphan")

    def check_completion_status(self):
        """Check if all places are visited and update completed status"""
        if not self.places:
            self.completed = False
            return
        
        all_visited = all(place.visited for place in self.places)
        self.completed = all_visited


class Place(Base):
    __tablename__ = "places"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False, index=True)
    external_id = Column(String(255), nullable=False)
    title = Column(String(255), nullable=True)
    image_url = Column(String(512), nullable=True)
    visited = Column(Boolean, default=False)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    project = relationship("Project", back_populates="places")

    __table_args__ = (
        # Unique constraint on external_id within a project
        # This is handled at application level for more control
    )
