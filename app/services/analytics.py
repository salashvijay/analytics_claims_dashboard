"""Analytics service for dashboard metrics."""

import logging
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models.db import Claim, ClaimMetric, SystemMetric, ClaimStatusEnum, ClaimPriority

logger = logging.getLogger(__name__)


class AnalyticsService:
    """Service for computing dashboard analytics."""

    def __init__(self, session: Session):
        """Initialize with database session."""
        self.session = session

    def get_summary_metrics(self) -> Dict:
        """Get summary metrics for dashboard."""
        try:
            # Total claims
            total_claims = self.session.query(func.count(Claim.id)).scalar() or 0
            
            # Claims by status
            status_counts = self.session.query(
                Claim.status,
                func.count(Claim.id).label('count')
            ).group_by(Claim.status).all()
            
            status_dict = {status.value: count for status, count in status_counts}
            
            # Financial metrics
            financials = self.session.query(
                func.sum(Claim.claim_amount).label('submitted'),
                func.sum(Claim.approved_amount).label('approved'),
                func.sum(Claim.paid_amount).label('paid')
            ).first()
            
            # Processing metrics
            approved_claims = self.session.query(Claim).filter(
                Claim.status == ClaimStatusEnum.APPROVED
            ).all()
            
            processing_times = []
            for claim in approved_claims:
                if claim.submitted_date and claim.resolution_date:
                    delta = (claim.resolution_date - claim.submitted_date).total_seconds() / 3600
                    processing_times.append(delta)
            
            avg_processing = sum(processing_times) / len(processing_times) if processing_times else 0
            
            # Approval rate
            approval_count = len(approved_claims)
            approval_rate = (approval_count / total_claims * 100) if total_claims > 0 else 0
            
            return {
                'total_claims': total_claims,
                'claims_approved': status_dict.get('approved', 0),
                'claims_rejected': status_dict.get('rejected', 0),
                'claims_pending': status_dict.get('submitted', 0) + status_dict.get('under_review', 0),
                'claims_paid': status_dict.get('paid', 0),
                'submitted_amount': float(financials.submitted or 0),
                'approved_amount': float(financials.approved or 0),
                'paid_amount': float(financials.paid or 0),
                'avg_processing_days': avg_processing / 24,
                'approval_rate': round(approval_rate, 2),
                'savings_amount': float((financials.submitted or 0) - (financials.approved or 0))
            }

        except Exception as e:
            logger.error(f"Error computing summary metrics: {e}")
            raise

    def get_claims_by_type(self) -> List[Dict]:
        """Get claims distribution by type."""
        try:
            results = self.session.query(
                Claim.claim_type,
                func.count(Claim.id).label('count'),
                func.sum(Claim.claim_amount).label('total_amount'),
                func.sum(Claim.approved_amount).label('approved_amount')
            ).group_by(Claim.claim_type).all()
            
            return [
                {
                    'type': r[0],
                    'count': r[1],
                    'total_amount': float(r[2] or 0),
                    'approved_amount': float(r[3] or 0)
                }
                for r in results
            ]
        except Exception as e:
            logger.error(f"Error getting claims by type: {e}")
            raise

    def get_claims_by_status(self) -> List[Dict]:
        """Get claims distribution by status."""
        try:
            results = self.session.query(
                Claim.status,
                func.count(Claim.id).label('count'),
                func.avg(Claim.processing_days).label('avg_days')
            ).group_by(Claim.status).all()
            
            return [
                {
                    'status': r[0].value if r[0] else 'unknown',
                    'count': r[1],
                    'avg_processing_days': round(float(r[2] or 0), 2)
                }
                for r in results
            ]
        except Exception as e:
            logger.error(f"Error getting claims by status: {e}")
            raise

    def get_claims_by_priority(self) -> List[Dict]:
        """Get claims distribution by priority."""
        try:
            results = self.session.query(
                Claim.priority,
                func.count(Claim.id).label('count'),
                func.sum(Claim.claim_amount).label('total_amount')
            ).group_by(Claim.priority).all()
            
            return [
                {
                    'priority': r[0].value if r[0] else 'unknown',
                    'count': r[1],
                    'total_amount': float(r[2] or 0)
                }
                for r in results
            ]
        except Exception as e:
            logger.error(f"Error getting claims by priority: {e}")
            raise

    def get_daily_metrics(self, days: int = 30) -> List[Dict]:
        """Get daily aggregated metrics for trend analysis."""
        try:
            cutoff_date = datetime.utcnow() - timedelta(days=days)
            
            results = self.session.query(
                func.date(Claim.submitted_date).label('date'),
                func.count(Claim.id).label('claims_count'),
                func.sum(Claim.claim_amount).label('submitted_amount'),
                func.sum(Claim.approved_amount).label('approved_amount')
            ).filter(
                Claim.submitted_date >= cutoff_date
            ).group_by(
                func.date(Claim.submitted_date)
            ).order_by(
                func.date(Claim.submitted_date)
            ).all()
            
            return [
                {
                    'date': str(r[0]),
                    'claims_count': r[1],
                    'submitted_amount': float(r[2] or 0),
                    'approved_amount': float(r[3] or 0)
                }
                for r in results
            ]
        except Exception as e:
            logger.error(f"Error getting daily metrics: {e}")
            raise

    def get_processing_time_distribution(self) -> List[Dict]:
        """Get distribution of processing times."""
        try:
            completed_claims = self.session.query(Claim).filter(
                Claim.resolution_date.isnot(None),
                Claim.submitted_date.isnot(None)
            ).all()
            
            # Bucket processing times
            buckets = {
                '0-7 days': 0,
                '8-14 days': 0,
                '15-30 days': 0,
                '31-60 days': 0,
                '60+ days': 0
            }
            
            for claim in completed_claims:
                days = (claim.resolution_date - claim.submitted_date).days
                if days <= 7:
                    buckets['0-7 days'] += 1
                elif days <= 14:
                    buckets['8-14 days'] += 1
                elif days <= 30:
                    buckets['15-30 days'] += 1
                elif days <= 60:
                    buckets['31-60 days'] += 1
                else:
                    buckets['60+ days'] += 1
            
            return [
                {'bucket': k, 'count': v}
                for k, v in buckets.items()
            ]
        except Exception as e:
            logger.error(f"Error getting processing distribution: {e}")
            raise

    def get_top_claim_types(self, limit: int = 10) -> List[Dict]:
        """Get top claim types by frequency and amount."""
        try:
            results = self.session.query(
                Claim.claim_type,
                func.count(Claim.id).label('count'),
                func.sum(Claim.claim_amount).label('total_amount'),
                func.avg(Claim.claim_amount).label('avg_amount'),
                func.sum(Claim.approved_amount).label('approved_amount')
            ).group_by(
                Claim.claim_type
            ).order_by(
                func.count(Claim.id).desc()
            ).limit(limit).all()
            
            return [
                {
                    'claim_type': r[0],
                    'count': r[1],
                    'total_submitted': float(r[2] or 0),
                    'avg_claim': float(r[3] or 0),
                    'total_approved': float(r[4] or 0),
                    'approval_rate': round(float((r[4] or 0) / (r[2] or 1) * 100), 2)
                }
                for r in results
            ]
        except Exception as e:
            logger.error(f"Error getting top claim types: {e}")
            raise

    def get_claims_awaiting_action(self, limit: int = 20) -> List[Dict]:
        """Get claims pending review or approval."""
        try:
            claims = self.session.query(Claim).filter(
                Claim.status.in_([ClaimStatusEnum.SUBMITTED, ClaimStatusEnum.UNDER_REVIEW])
            ).order_by(
                Claim.submitted_date
            ).limit(limit).all()
            
            return [claim.to_dict() for claim in claims]
        except Exception as e:
            logger.error(f"Error getting claims awaiting action: {e}")
            raise

    def get_high_value_claims(self, threshold: float = 10000, limit: int = 20) -> List[Dict]:
        """Get high-value claims."""
        try:
            claims = self.session.query(Claim).filter(
                Claim.claim_amount >= threshold
            ).order_by(
                Claim.claim_amount.desc()
            ).limit(limit).all()
            
            return [claim.to_dict() for claim in claims]
        except Exception as e:
            logger.error(f"Error getting high-value claims: {e}")
            raise

    def save_system_metrics(self, metrics: Dict) -> SystemMetric:
        """Save aggregated system metrics."""
        try:
            system_metric = SystemMetric(
                metric_date=datetime.utcnow(),
                total_claims=metrics.get('total_claims'),
                claims_submitted=metrics.get('claims_submitted'),
                claims_approved=metrics.get('claims_approved'),
                claims_rejected=metrics.get('claims_rejected'),
                total_submitted_amount=metrics.get('submitted_amount'),
                total_approved_amount=metrics.get('approved_amount'),
                avg_processing_days=metrics.get('avg_processing_days'),
                approval_rate=metrics.get('approval_rate'),
                total_paid_amount=metrics.get('paid_amount')
            )
            
            self.session.add(system_metric)
            self.session.commit()
            
            logger.info("System metrics saved")
            return system_metric
        except Exception as e:
            logger.error(f"Error saving system metrics: {e}")
            self.session.rollback()
            raise
