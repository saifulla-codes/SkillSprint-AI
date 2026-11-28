from datetime import datetime, timezone, date
from sqlalchemy import Column, Integer, String, DateTime, Date, ForeignKey, Text
from sqlalchemy.orm import relationship
from werkzeug.security import generate_password_hash, check_password_hash
from app.database import Base
from app.utils.timezone import get_current_local_date

class User(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    profile = relationship("UserProfile", back_populates="user", uselist=False, cascade="all, delete-orphan")
    assessments = relationship("SkillAssessment", back_populates="user", cascade="all, delete-orphan")
    roadmaps = relationship("LearningRoadmap", back_populates="user", cascade="all, delete-orphan")
    task_completions = relationship("UserTaskCompletion", back_populates="user", cascade="all, delete-orphan")
    experiment_assignment = relationship("ExperimentAssignment", back_populates="user", uselist=False, cascade="all, delete-orphan")
    exposures = relationship("ExperimentExposure", back_populates="user", cascade="all, delete-orphan")

    def set_password(self, password: str):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        return {
            "id": self.id,
            "email": self.email,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "profile": self.profile.to_dict() if self.profile else None
        }


class UserProfile(Base):
    __tablename__ = 'user_profiles'

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), unique=True, nullable=False)
    display_name = Column(String(100), nullable=False)
    career_goal = Column(String(50), nullable=False, default='AI/ML') # AI/ML, Data Science, Web Development, Python Development
    experience_level = Column(String(30), default='Beginner') # Beginner, Intermediate, Advanced
    daily_goal_minutes = Column(Integer, default=20)
    streak_count = Column(Integer, default=0)
    longest_streak = Column(Integer, default=0)
    total_points = Column(Integer, default=0)
    last_active_date = Column(Date, nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    user = relationship("User", back_populates="profile")

    @property
    def current_streak(self) -> int:
        if not self.last_active_date:
            return 0
        today = get_current_local_date()
        days_diff = (today - self.last_active_date).days
        if days_diff < 0:
            return self.streak_count or 1
        if days_diff > 1:
            return 0
        return self.streak_count or 0

    def record_activity(self, active_date=None):
        today = active_date or get_current_local_date()
        if self.last_active_date is None:
            self.streak_count = 1
        elif self.last_active_date == today:
            pass  # Already recorded today in local calendar day
        elif (today - self.last_active_date).days == 1:
            self.streak_count += 1
        elif (today - self.last_active_date).days <= 0:
            pass  # Same day or clock boundary guard
        else:
            self.streak_count = 1  # Reset streak if broken
        
        if (self.streak_count or 0) > (self.longest_streak or 0):
            self.longest_streak = self.streak_count
        self.last_active_date = today

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "display_name": self.display_name,
            "career_goal": self.career_goal,
            "experience_level": self.experience_level,
            "daily_goal_minutes": self.daily_goal_minutes,
            "streak_count": self.current_streak,
            "longest_streak": self.longest_streak,
            "total_points": self.total_points,
            "last_active_date": self.last_active_date.isoformat() if self.last_active_date else None
        }
