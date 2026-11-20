from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Boolean, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship
from app.database import Base

class DailyTask(Base):
    __tablename__ = 'daily_tasks'

    id = Column(Integer, primary_key=True)
    milestone_id = Column(Integer, ForeignKey('roadmap_milestones.id', ondelete='SET NULL'), nullable=True)
    career_goal = Column(String(50), nullable=False, index=True)
    title = Column(String(150), nullable=False)
    description = Column(Text, nullable=False)
    instructions = Column(Text, nullable=False)
    difficulty = Column(String(20), nullable=False, default='Beginner') # Beginner, Intermediate, Advanced
    estimated_minutes = Column(Integer, nullable=False, default=15)
    points = Column(Integer, nullable=False, default=50)
    starter_code = Column(Text, nullable=True)
    solution_code = Column(Text, nullable=True)
    test_cases = Column(JSONB, default=list) # [{input, expected_output, description}]
    is_first_task = Column(Boolean, default=False, index=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    milestone = relationship("RoadmapMilestone", back_populates="tasks")
    completions = relationship("UserTaskCompletion", back_populates="task", cascade="all, delete-orphan")

    def to_dict(self):
        return {
            "id": self.id,
            "milestone_id": self.milestone_id,
            "career_goal": self.career_goal,
            "title": self.title,
            "description": self.description,
            "instructions": self.instructions,
            "difficulty": self.difficulty,
            "estimated_minutes": self.estimated_minutes,
            "points": self.points,
            "starter_code": self.starter_code,
            "test_cases": self.test_cases or [],
            "is_first_task": self.is_first_task
        }


class UserTaskCompletion(Base):
    __tablename__ = 'user_task_completions'

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    task_id = Column(Integer, ForeignKey('daily_tasks.id', ondelete='CASCADE'), nullable=False, index=True)
    status = Column(String(20), nullable=False, default='started') # 'started', 'completed'
    submitted_code = Column(Text, nullable=True)
    points_earned = Column(Integer, default=0)
    time_taken_seconds = Column(Integer, default=0)
    started_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    completed_at = Column(DateTime(timezone=True), nullable=True)

    __table_args__ = (
        UniqueConstraint('user_id', 'task_id', name='uq_user_task'),
    )

    user = relationship("User", back_populates="task_completions")
    task = relationship("DailyTask", back_populates="completions")

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "task_id": self.task_id,
            "status": self.status,
            "submitted_code": self.submitted_code,
            "points_earned": self.points_earned,
            "time_taken_seconds": self.time_taken_seconds,
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "task": self.task.to_dict() if self.task else None
        }
