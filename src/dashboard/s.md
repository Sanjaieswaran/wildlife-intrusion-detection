"""
Flask Dashboard Application
==========================

Web-based monitoring dashboard for wildlife detection system.
"""
"""
from flask import Flask, render_template, jsonify, request, send_file
from flask_cors import CORS
import sqlite3
import json
import time
from datetime import datetime, timedelta
import logging
import os
from pathlib import Path
import plotly.graph_objs as go
import plotly.utils


def create_dashboard_app(config):
    """(Create and configure Flask application.)"""
    app = Flask(__name__)
    CORS(app)
    
    # Configure logging
    logger = logging.getLogger(__name__)
    
    # Database path
    db_path = config['database']['path']
    
    def get_db_connection():
        """Get database connection."""
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    @app.route('/')
    def dashboard():
        """Main dashboard page."""
        return render_template('dashboard.html')
    
    @app.route('/api/stats')
    def get_stats():
        """Get detection statistics."""
        try:
            conn = get_db_connection()
            
            # Total detections
            total_detections = conn.execute(
                'SELECT COUNT(*) as count FROM detections'
            ).fetchone()['count']
            
            # Today's detections
            today = datetime.now().strftime('%Y-%m-%d')
            today_detections = conn.execute(
                'SELECT COUNT(*) as count FROM detections WHERE DATE(timestamp) = ?',
                (today,)
            ).fetchone()['count']
            
            # Species breakdown
            species_stats = conn.execute('''
                SELECT species, COUNT(*) as count, 
                      MAX(confidence) as max_confidence,
                      AVG(confidence) as avg_confidence
                FROM detections 
                GROUP BY species 
                ORDER BY count DESC
            ''').fetchall()
            
            # Recent alerts
            recent_alerts = conn.execute('''
                SELECT species, confidence, timestamp, risk_level
                FROM detections 
                WHERE alert_sent = 1 
                ORDER BY timestamp DESC 
                LIMIT 10
            ''').fetchall()
            
            conn.close()
            
            return jsonify({
                'total_detections': total_detections,
                'today_detections': today_detections,
                'species_stats': [dict(row) for row in species_stats],
                'recent_alerts': [dict(row) for row in recent_alerts]
            })
            
        except Exception as e:
            logger.error(f"Error getting stats: {e}")
            return jsonify({'error': str(e)}), 500
    
    # ... (rest of your routes and code)

    return app

# (You would need your dashboard.html template file under templates folder)

"""
"""
Flask Dashboard Application
==========================
Web-based monitoring dashboard for wildlife detection system.
"""