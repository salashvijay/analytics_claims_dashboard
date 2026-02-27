"""REST API for dashboard."""

import logging
from datetime import datetime, timedelta
from flask import Blueprint, request, jsonify, session as flask_session
from functools import wraps
from sqlalchemy.orm import Session

from app.services.analytics import AnalyticsService
from app.models.db import Claim, ClaimNote, init_db
from app.config.settings import config

logger = logging.getLogger(__name__)

# Create blueprints
api_bp = Blueprint('api', __name__, url_prefix='/api')


def get_db_session() -> Session:
    """Get database session."""
    _, SessionLocal = init_db(config.database.url)
    return SessionLocal()


def require_auth(f):
    """Require authentication."""
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in flask_session:
            return jsonify({'error': 'Unauthorized'}), 401
        return f(*args, **kwargs)
    return decorated


@api_bp.route('/health', methods=['GET'])
def health():
    """Health check."""
    return jsonify({
        'status': 'healthy',
        'service': 'claims-dashboard',
        'version': '1.0.0',
        'timestamp': datetime.utcnow().isoformat()
    }), 200


@api_bp.route('/summary', methods=['GET'])
@require_auth
def get_summary():
    """Get summary metrics."""
    try:
        session = get_db_session()
        analytics = AnalyticsService(session)
        metrics = analytics.get_summary_metrics()
        session.close()
        return jsonify(metrics), 200
    except Exception as e:
        logger.error(f"Error getting summary: {e}")
        return jsonify({'error': str(e)}), 500


@api_bp.route('/claims-by-type', methods=['GET'])
@require_auth
def get_claims_by_type():
    """Get claims distribution by type."""
    try:
        session = get_db_session()
        analytics = AnalyticsService(session)
        data = analytics.get_claims_by_type()
        session.close()
        return jsonify({'data': data}), 200
    except Exception as e:
        logger.error(f"Error getting claims by type: {e}")
        return jsonify({'error': str(e)}), 500


@api_bp.route('/claims-by-status', methods=['GET'])
@require_auth
def get_claims_by_status():
    """Get claims distribution by status."""
    try:
        session = get_db_session()
        analytics = AnalyticsService(session)
        data = analytics.get_claims_by_status()
        session.close()
        return jsonify({'data': data}), 200
    except Exception as e:
        logger.error(f"Error getting claims by status: {e}")
        return jsonify({'error': str(e)}), 500


@api_bp.route('/claims-by-priority', methods=['GET'])
@require_auth
def get_claims_by_priority():
    """Get claims by priority."""
    try:
        session = get_db_session()
        analytics = AnalyticsService(session)
        data = analytics.get_claims_by_priority()
        session.close()
        return jsonify({'data': data}), 200
    except Exception as e:
        logger.error(f"Error getting claims by priority: {e}")
        return jsonify({'error': str(e)}), 500


@api_bp.route('/daily-metrics', methods=['GET'])
@require_auth
def get_daily_metrics():
    """Get daily trend metrics."""
    try:
        days = request.args.get('days', 30, type=int)
        session = get_db_session()
        analytics = AnalyticsService(session)
        data = analytics.get_daily_metrics(days)
        session.close()
        return jsonify({'data': data}), 200
    except Exception as e:
        logger.error(f"Error getting daily metrics: {e}")
        return jsonify({'error': str(e)}), 500


@api_bp.route('/processing-time-distribution', methods=['GET'])
@require_auth
def get_processing_distribution():
    """Get processing time distribution."""
    try:
        session = get_db_session()
        analytics = AnalyticsService(session)
        data = analytics.get_processing_time_distribution()
        session.close()
        return jsonify({'data': data}), 200
    except Exception as e:
        logger.error(f"Error getting processing distribution: {e}")
        return jsonify({'error': str(e)}), 500


@api_bp.route('/top-claim-types', methods=['GET'])
@require_auth
def get_top_claim_types():
    """Get top claim types."""
    try:
        limit = request.args.get('limit', 10, type=int)
        session = get_db_session()
        analytics = AnalyticsService(session)
        data = analytics.get_top_claim_types(limit)
        session.close()
        return jsonify({'data': data}), 200
    except Exception as e:
        logger.error(f"Error getting top claim types: {e}")
        return jsonify({'error': str(e)}), 500


@api_bp.route('/claims-awaiting-action', methods=['GET'])
@require_auth
def get_awaiting_action():
    """Get claims awaiting action."""
    try:
        limit = request.args.get('limit', 20, type=int)
        session = get_db_session()
        analytics = AnalyticsService(session)
        data = analytics.get_claims_awaiting_action(limit)
        session.close()
        return jsonify({'data': data}), 200
    except Exception as e:
        logger.error(f"Error getting awaiting action: {e}")
        return jsonify({'error': str(e)}), 500


@api_bp.route('/high-value-claims', methods=['GET'])
@require_auth
def get_high_value():
    """Get high-value claims."""
    try:
        threshold = request.args.get('threshold', 10000, type=float)
        limit = request.args.get('limit', 20, type=int)
        session = get_db_session()
        analytics = AnalyticsService(session)
        data = analytics.get_high_value_claims(threshold, limit)
        session.close()
        return jsonify({'data': data}), 200
    except Exception as e:
        logger.error(f"Error getting high-value claims: {e}")
        return jsonify({'error': str(e)}), 500


@api_bp.route('/claims', methods=['GET'])
@require_auth
def get_claims():
    """Get claims with filters and pagination."""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', config.api.paginate_per_page, type=int)
        status = request.args.get('status')
        claim_type = request.args.get('type')
        
        session = get_db_session()
        query = session.query(Claim)
        
        if status:
            query = query.filter(Claim.status == status)
        if claim_type:
            query = query.filter(Claim.claim_type == claim_type)
        
        total = query.count()
        claims = query.offset((page - 1) * per_page).limit(per_page).all()
        
        session.close()
        
        return jsonify({
            'total': total,
            'page': page,
            'per_page': per_page,
            'data': [c.to_dict() for c in claims]
        }), 200
    except Exception as e:
        logger.error(f"Error getting claims: {e}")
        return jsonify({'error': str(e)}), 500


@api_bp.route('/claims/<claim_id>', methods=['GET'])
@require_auth
def get_claim_detail(claim_id):
    """Get claim details."""
    try:
        session = get_db_session()
        claim = session.query(Claim).filter(Claim.claim_id == claim_id).first()
        
        if not claim:
            session.close()
            return jsonify({'error': 'Claim not found'}), 404
        
        # Get notes
        notes = session.query(ClaimNote).filter(
            ClaimNote.claim_id == claim.id
        ).all()
        
        claim_data = claim.to_dict()
        claim_data['notes'] = [
            {
                'id': n.id,
                'text': n.note_text,
                'created_by': n.created_by,
                'created_at': n.created_at.isoformat() if n.created_at else None
            }
            for n in notes
        ]
        
        session.close()
        return jsonify(claim_data), 200
    except Exception as e:
        logger.error(f"Error getting claim detail: {e}")
        return jsonify({'error': str(e)}), 500


@api_bp.route('/claims/<claim_id>/notes', methods=['POST'])
@require_auth
def add_claim_note(claim_id):
    """Add note to claim."""
    try:
        data = request.get_json()
        note_text = data.get('note')
        
        if not note_text:
            return jsonify({'error': 'Note text required'}), 400
        
        session = get_db_session()
        claim = session.query(Claim).filter(Claim.claim_id == claim_id).first()
        
        if not claim:
            session.close()
            return jsonify({'error': 'Claim not found'}), 404
        
        note = ClaimNote(
            claim_id=claim.id,
            note_text=note_text,
            created_by=flask_session.get('username', 'anonymous')
        )
        
        session.add(note)
        session.commit()
        session.close()
        
        return jsonify({'success': True, 'note_id': note.id}), 201
    except Exception as e:
        logger.error(f"Error adding note: {e}")
        return jsonify({'error': str(e)}), 500


def register_blueprint(app):
    """Register API blueprint."""
    app.register_blueprint(api_bp)
    logger.info("API blueprint registered")
