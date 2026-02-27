"""Database models for Claims Dashboard."""

from datetime import datetime
from enum import Enum
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Boolean, Text, ForeignKey, Enum as SQLEnum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship

Base = declarative_base()


class ClaimStatusEnum(str, Enum):
    """Claim status enumeration."""
    SUBMITTED = 'submitted'
    UNDER_REVIEW = 'under_review'
    APPROVED = 'approved'
    REJECTED = 'rejected'
    PAID = 'paid'
    APPEALED = 'appealed'


class ClaimPriority(str, Enum):
    """Claim priority levels."""
    LOW = 'low'
    MEDIUM = 'medium'
    HIGH = 'high'
    CRITICAL = 'critical'


class Claim(Base):
    """Claims table."""
    __tablename__ = 'claims'

    id = Column(Integer, primary_key=True)
    claim_id = Column(String(50), unique=True, nullable=False, index=True)
    claim_amount = Column(Float, nullable=False)
    status = Column(SQLEnum(ClaimStatusEnum), default=ClaimStatusEnum.SUBMITTED, nullable=False)
    priority = Column(SQLEnum(ClaimPriority), default=ClaimPriority.MEDIUM, nullable=False)
    
    # Claim details
    customer_id = Column(String(50), nullable=False, index=True)
    claim_type = Column(String(100), nullable=False)  # medical, auto, property, etc.
    description = Column(Text)
    
    # Timestamps
    submitted_date = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    last_updated = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    resolution_date = Column(DateTime)
    
    # Processing
    assigned_to = Column(String(100))
    processing_days = Column(Integer)
    
    # Financial data
    approved_amount = Column(Float)
    paid_amount = Column(Float, default=0.0)
    
    # Relations
    metrics = relationship('ClaimMetric', back_populates='claim', cascade='all, delete-orphan')
    notes = relationship('ClaimNote', back_populates='claim', cascade='all, delete-orphan')
    
    def to_dict(self):
        """Convert to dictionary."""
        return {
            'id': self.id,
            'claim_id': self.claim_id,
            'claim_amount': self.claim_amount,
            'status': self.status.value if self.status else None,
            'priority': self.priority.value if self.priority else None,
            'customer_id': self.customer_id,
            'claim_type': self.claim_type,
            'submitted_date': self.submitted_date.isoformat() if self.submitted_date else None,
            'approved_amount': self.approved_amount,
            'paid_amount': self.paid_amount,
            'processing_days': self.processing_days,
            'assigned_to': self.assigned_to
        }


class ClaimMetric(Base):
    """Claims metrics/analytics."""
    __tablename__ = 'claim_metrics'

    id = Column(Integer, primary_key=True)
    claim_id = Column(Integer, ForeignKey('claims.id'), nullable=False, index=True)
    
    # Processing metrics
    processing_time_hours = Column(Float)
    review_count = Column(Integer, default=0)
    appeal_count = Column(Integer, default=0)
    
    # Financial metrics
    approval_rate = Column(Float)  # 0-1
    cost_ratio = Column(Float)  # approved/submitted
    savings_amount = Column(Float)  # claim_amount - approved_amount
    
    # Date metrics
    metric_date = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    
    claim = relationship('Claim', back_populates='metrics')
    
    def to_dict(self):
        return {
            'metric_date': self.metric_date.isoformat() if self.metric_date else None,
            'processing_time_hours': self.processing_time_hours,
            'review_count': self.review_count,
            'appeal_count': self.appeal_count,
            'approval_rate': self.approval_rate,
            'cost_ratio': self.cost_ratio,
            'savings_amount': self.savings_amount
        }


class ClaimNote(Base):
    """Claim notes/comments."""
    __tablename__ = 'claim_notes'

    id = Column(Integer, primary_key=True)
    claim_id = Column(Integer, ForeignKey('claims.id'), nullable=False, index=True)
    note_text = Column(Text, nullable=False)
    created_by = Column(String(100), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    claim = relationship('Claim', back_populates='notes')


class DashboardUser(Base):
    """Dashboard users."""
    __tablename__ = 'dashboard_users'

    id = Column(Integer, primary_key=True)
    username = Column(String(100), unique=True, nullable=False, index=True)
    email = Column(String(100), unique=True, nullable=False)
    role = Column(String(50), nullable=False)  # admin, manager, analyst, viewer
    
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_login = Column(DateTime)
    
    # Preferences
    theme = Column(String(20), default='light')  # light, dark
    dashboard_layout = Column(String(20), default='default')


class Report(Base):
    """Generated reports."""
    __tablename__ = 'reports'

    id = Column(Integer, primary_key=True)
    report_id = Column(String(50), unique=True, nullable=False)
    report_type = Column(String(100), nullable=False)  # summary, detailed, custom
    report_format = Column(String(20), nullable=False)  # pdf, csv, excel
    
    title = Column(String(255), nullable=False)
    description = Column(Text)
    
    # Report data
    row_count = Column(Integer)
    file_path = Column(String(500))
    file_size_mb = Column(Float)
    
    # Filter criteria
    filters = Column(Text)  # JSON string of applied filters
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    created_by = Column(String(100), nullable=False)
    expires_at = Column(DateTime)
    
    def to_dict(self):
        return {
            'report_id': self.report_id,
            'report_type': self.report_type,
            'report_format': self.report_format,
            'title': self.title,
            'row_count': self.row_count,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'created_by': self.created_by,
            'file_size_mb': self.file_size_mb
        }


class SystemMetric(Base):
    """System-wide aggregated metrics."""
    __tablename__ = 'system_metrics'

    id = Column(Integer, primary_key=True)
    metric_date = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    
    # Count metrics
    total_claims = Column(Integer)
    claims_submitted = Column(Integer)
    claims_approved = Column(Integer)
    claims_rejected = Column(Integer)
    claims_pending = Column(Integer)
    
    # Financial metrics
    total_submitted_amount = Column(Float)
    total_approved_amount = Column(Float)
    total_paid_amount = Column(Float)
    average_claim_value = Column(Float)
    
    # Processing metrics
    avg_processing_days = Column(Float)
    claims_processed_today = Column(Integer)
    approval_rate = Column(Float)
    
    # Performance metrics
    resolving_time_hours = Column(Float)
    pending_claims = Column(Integer)
    
    def to_dict(self):
        return {
            'metric_date': self.metric_date.isoformat() if self.metric_date else None,
            'total_claims': self.total_claims,
            'claims_approved': self.claims_approved,
            'claims_rejected': self.claims_rejected,
            'total_submitted_amount': self.total_submitted_amount,
            'total_approved_amount': self.total_approved_amount,
            'avg_processing_days': self.avg_processing_days,
            'approval_rate': self.approval_rate,
            'pending_claims': self.pending_claims
        }


def init_db(database_url: str):
    """Initialize database."""
    engine = create_engine(database_url, echo=False)
    Base.metadata.create_all(engine)
    return engine, sessionmaker(bind=engine)
