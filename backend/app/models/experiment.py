from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship
from app.database import Base

class ExperimentAssignment(Base):
    __tablename__ = 'experiment_assignments'

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False, unique=True)
    experiment_name = Column(String(80), nullable=False, default='onboarding_flow_experiment')
    variant = Column(String(40), nullable=False) # 'quick_start' or 'guided_start'
    flagsmith_identity = Column(String(100), nullable=False)
    assigned_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    __table_args__ = (
        UniqueConstraint('user_id', 'experiment_name', name='uq_user_experiment'),
    )

    user = relationship("User", back_populates="experiment_assignment")

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "experiment_name": self.experiment_name,
            "variant": self.variant,
            "flagsmith_identity": self.flagsmith_identity,
            "assigned_at": self.assigned_at.isoformat() if self.assigned_at else None
        }


class ExperimentExposure(Base):
    __tablename__ = 'experiment_exposures'

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    experiment_name = Column(String(80), nullable=False, default='onboarding_flow_experiment')
    variant = Column(String(40), nullable=False)
    exposure_step = Column(String(50), nullable=False) # 'onboarding_view'
    exposed_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    client_metadata = Column(JSONB, default=dict)

    __table_args__ = (
        UniqueConstraint('user_id', 'experiment_name', 'exposure_step', name='uq_user_exp_exposure'),
    )

    user = relationship("User", back_populates="exposures")

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "experiment_name": self.experiment_name,
            "variant": self.variant,
            "exposure_step": self.exposure_step,
            "exposed_at": self.exposed_at.isoformat() if self.exposed_at else None,
            "client_metadata": self.client_metadata
        }


class AnalyticsEvent(Base):
    __tablename__ = 'analytics_events'

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='SET NULL'), nullable=True, index=True)
    experiment_name = Column(String(80), nullable=True)
    variant = Column(String(40), nullable=True)
    event_name = Column(String(80), nullable=False, index=True) # exposure, onboarding_completed, first_task_started, first_task_completed
    idempotency_key = Column(String(150), unique=True, nullable=False)
    properties = Column(JSONB, default=dict)
    event_timestamp = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "experiment_name": self.experiment_name,
            "variant": self.variant,
            "event_name": self.event_name,
            "idempotency_key": self.idempotency_key,
            "properties": self.properties,
            "event_timestamp": self.event_timestamp.isoformat() if self.event_timestamp else None
        }
