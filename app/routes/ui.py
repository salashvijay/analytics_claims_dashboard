"""Web UI routes for dashboard."""

import logging
from flask import Blueprint, render_template, session, redirect, url_for

logger = logging.getLogger(__name__)

ui_bp = Blueprint('ui', __name__)


def require_login(f):
    """Require login decorator."""
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('ui.login'))
        return f(*args, **kwargs)
    return decorated


@ui_bp.route('/', methods=['GET'])
def index():
    """Home page - redirect to dashboard."""
    if 'user_id' in session:
        return redirect(url_for('ui.dashboard'))
    return redirect(url_for('ui.login'))


@ui_bp.route('/login', methods=['GET'])
def login():
    """Login page."""
    return render_template('login.html')


@ui_bp.route('/dashboard', methods=['GET'])
@require_login
def dashboard():
    """Main dashboard."""
    return render_template('dashboard.html')


@ui_bp.route('/claims', methods=['GET'])
@require_login
def claims():
    """Claims list page."""
    return render_template('claims.html')


@ui_bp.route('/claims/<claim_id>', methods=['GET'])
@require_login
def claim_detail(claim_id):
    """Claim detail page."""
    return render_template('claim_detail.html', claim_id=claim_id)


@ui_bp.route('/analytics', methods=['GET'])
@require_login
def analytics():
    """Analytics page."""
    return render_template('analytics.html')


@ui_bp.route('/reports', methods=['GET'])
@require_login
def reports():
    """Reports page."""
    return render_template('reports.html')


@ui_bp.route('/profile', methods=['GET'])
@require_login
def profile():
    """User profile page."""
    return render_template('profile.html')


def register_blueprint(app):
    """Register UI blueprint."""
    app.register_blueprint(ui_bp)
    logger.info("UI blueprint registered")
