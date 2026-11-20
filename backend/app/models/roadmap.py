from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Boolean, Numeric
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship
from app.database import Base

class SkillAssessment(Base):
    __tablename__ = 'skill_assessments'

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    career_goal = Column(String(50), nullable=False)
    coding_experience_years = Column(String(20)) # '0', '<1', '1-3', '3+'
    familiar_technologies = Column(JSONB, default=list)
    preferred_learning_style = Column(String(30)) # 'hands_on', 'visual', 'conceptual'
    weekly_hours_commitment = Column(Integer, default=5)
    assessed_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    user = relationship("User", back_populates="assessments")

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "career_goal": self.career_goal,
            "coding_experience_years": self.coding_experience_years,
            "familiar_technologies": self.familiar_technologies,
            "preferred_learning_style": self.preferred_learning_style,
            "weekly_hours_commitment": self.weekly_hours_commitment,
            "assessed_at": self.assessed_at.isoformat() if self.assessed_at else None
        }


class LearningRoadmap(Base):
    __tablename__ = 'learning_roadmaps'

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    career_goal = Column(String(50), nullable=False)
    title = Column(String(150), nullable=False)
    description = Column(Text, nullable=True)
    total_stages = Column(Integer, default=4)
    current_stage = Column(Integer, default=1)
    progress_percentage = Column(Numeric(5, 2), default=0.00)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    user = relationship("User", back_populates="roadmaps")
    milestones = relationship("RoadmapMilestone", back_populates="roadmap", order_by="RoadmapMilestone.stage_number", cascade="all, delete-orphan")

    def recalculate_progress(self):
        if not self.milestones:
            self.progress_percentage = 0.00
            return
        completed = sum(1 for m in self.milestones if m.is_completed)
        self.progress_percentage = round((completed / len(self.milestones)) * 100, 2)

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "career_goal": self.career_goal,
            "title": self.title,
            "description": self.description,
            "total_stages": self.total_stages,
            "current_stage": self.current_stage,
            "progress_percentage": float(self.progress_percentage or 0.0),
            "is_active": self.is_active,
            "milestones": [m.to_dict() for m in self.milestones]
        }


class RoadmapMilestone(Base):
    __tablename__ = 'roadmap_milestones'

    id = Column(Integer, primary_key=True)
    roadmap_id = Column(Integer, ForeignKey('learning_roadmaps.id', ondelete='CASCADE'), nullable=False)
    stage_number = Column(Integer, nullable=False)
    title = Column(String(150), nullable=False)
    description = Column(Text, nullable=True)
    skills_covered = Column(JSONB, default=list)
    is_completed = Column(Boolean, default=False)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    sort_order = Column(Integer, default=0)

    roadmap = relationship("LearningRoadmap", back_populates="milestones")
    tasks = relationship("DailyTask", back_populates="milestone")

    def to_dict(self):
        return {
            "id": self.id,
            "roadmap_id": self.roadmap_id,
            "stage_number": self.stage_number,
            "title": self.title,
            "description": self.description,
            "skills_covered": self.skills_covered or [],
            "is_completed": self.is_completed,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None
        }
