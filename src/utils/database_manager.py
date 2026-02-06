




"""
Database Manager Module
======================

Handles SQLite database operations for wildlife detection system.
"""

import sqlite3
import logging
from pathlib import Path
import time
from datetime import datetime

class DatabaseManager:
    """Manages SQLite database for detection storage."""
    
    def __init__(self, config):
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.db_path = config['database']['path']
        
        # Ensure database directory exists
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        
        # Initialize database
        self._init_database()
    
    def _init_database(self):
        """Initialize database tables."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Create detections table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS detections (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp REAL NOT NULL,
                    frame_number INTEGER,
                    species TEXT NOT NULL,
                    confidence REAL NOT NULL,
                    bbox_x1 INTEGER,
                    bbox_y1 INTEGER,
                    bbox_x2 INTEGER,
                    bbox_y2 INTEGER,
                    center_x INTEGER,
                    center_y INTEGER,
                    risk_level TEXT,
                    alert_sent INTEGER DEFAULT 0,
                    image_path TEXT,
                    video_path TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Create alerts table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS alerts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    detection_id INTEGER,
                    alert_type TEXT NOT NULL,
                    status TEXT DEFAULT 'sent',
                    message TEXT,
                    timestamp REAL NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (detection_id) REFERENCES detections (id)
                )
            ''')
            
            # Create system_logs table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS system_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    log_level TEXT NOT NULL,
                    message TEXT NOT NULL,
                    module TEXT,
                    timestamp REAL NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            conn.commit()
            conn.close()
            
            self.logger.info("Database initialized successfully")
            
        except Exception as e:
            self.logger.error(f"Failed to initialize database: {e}")
            raise
    
    def save_detection(self, detection_data):
        """
        Save detection to database.
        
        Args:
            detection_data: Dictionary containing detection information
            
        Returns:
            int: Detection ID
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Determine risk level
            risk_level = self._get_risk_level(detection_data.get('species', ''))
            
            cursor.execute('''
                INSERT INTO detections (
                    timestamp, frame_number, species, confidence,
                    bbox_x1, bbox_y1, bbox_x2, bbox_y2,
                    center_x, center_y, risk_level, alert_sent, image_path
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                detection_data.get('timestamp', time.time()),
                detection_data.get('frame_number'),
                detection_data.get('species', 'Unknown'),
                detection_data.get('confidence', 0.0),
                detection_data.get('bbox', [None, None, None, None])[0],
                detection_data.get('bbox', [None, None, None, None])[1],
                detection_data.get('bbox', [None, None, None, None])[2],
                detection_data.get('bbox', [None, None, None, None])[3],
                detection_data.get('center', [None, None])[0] if detection_data.get('center') else None,
                detection_data.get('center', [None, None])[1] if detection_data.get('center') else None,
                risk_level,
                1 if detection_data.get('alert_required', False) else 0,
                detection_data.get('image_path')
            ))
            
            detection_id = cursor.lastrowid
            conn.commit()
            conn.close()
            
            self.logger.debug(f"Saved detection {detection_id} for species: {detection_data.get('species')}")
            return detection_id
            
        except Exception as e:
            self.logger.error(f"Failed to save detection: {e}")
            raise
    
    def save_alert(self, detection_id, alert_type, message, status='sent'):
        """Save alert information to database."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO alerts (detection_id, alert_type, status, message, timestamp)
                VALUES (?, ?, ?, ?, ?)
            ''', (detection_id, alert_type, status, message, time.time()))
            
            alert_id = cursor.lastrowid
            conn.commit()
            conn.close()
            
            self.logger.debug(f"Saved alert {alert_id} for detection {detection_id}")
            return alert_id
            
        except Exception as e:
            self.logger.error(f"Failed to save alert: {e}")
            raise
    
    def get_detections(self, limit=None, species=None, start_time=None, end_time=None):
        """Get detections with optional filtering."""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            
            query = "SELECT * FROM detections WHERE 1=1"
            params = []
            
            if species:
                query += " AND species = ?"
                params.append(species)
            
            if start_time:
                query += " AND timestamp >= ?"
                params.append(start_time)
            
            if end_time:
                query += " AND timestamp <= ?"
                params.append(end_time)
            
            query += " ORDER BY timestamp DESC"
            
            if limit:
                query += " LIMIT ?"
                params.append(limit)
            
            cursor = conn.cursor()
            cursor.execute(query, params)
            detections = cursor.fetchall()
            
            conn.close()
            return [dict(row) for row in detections]
            
        except Exception as e:
            self.logger.error(f"Failed to get detections: {e}")
            return []
    
    def get_statistics(self):
        """Get detection statistics."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            stats = {}
            
            # Total detections
            cursor.execute("SELECT COUNT(*) FROM detections")
            stats['total_detections'] = cursor.fetchone()[0]
            
            # Today's detections
            today = datetime.now().strftime('%Y-%m-%d')
            cursor.execute("SELECT COUNT(*) FROM detections WHERE DATE(datetime(timestamp, 'unixepoch')) = ?", (today,))
            stats['today_detections'] = cursor.fetchone()[0]
            
            # Species breakdown
            cursor.execute("""
                SELECT species, COUNT(*) as count, AVG(confidence) as avg_confidence
                FROM detections 
                GROUP BY species 
                ORDER BY count DESC
            """)
            stats['species_breakdown'] = [
                {'species': row[0], 'count': row[1], 'avg_confidence': row[2]}
                for row in cursor.fetchall()
            ]
            
            # Risk level breakdown
            cursor.execute("""
                SELECT risk_level, COUNT(*) as count
                FROM detections 
                GROUP BY risk_level
            """)
            stats['risk_breakdown'] = {row[0]: row[1] for row in cursor.fetchall()}
            
            conn.close()
            return stats
            
        except Exception as e:
            self.logger.error(f"Failed to get statistics: {e}")
            return {}
    
    def cleanup_old_data(self, retention_days=30):
        """Clean up old detection data."""
        try:
            cutoff_time = time.time() - (retention_days * 24 * 60 * 60)
            
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Delete old detections
            cursor.execute("DELETE FROM detections WHERE timestamp < ?", (cutoff_time,))
            deleted_detections = cursor.rowcount
            
            # Delete orphaned alerts
            cursor.execute("""
                DELETE FROM alerts 
                WHERE detection_id NOT IN (SELECT id FROM detections)
            """)
            deleted_alerts = cursor.rowcount
            
            # Delete old logs
            cursor.execute("DELETE FROM system_logs WHERE timestamp < ?", (cutoff_time,))
            deleted_logs = cursor.rowcount
            
            conn.commit()
            conn.close()
            
            self.logger.info(f"Cleanup complete: {deleted_detections} detections, {deleted_alerts} alerts, {deleted_logs} logs deleted")
            
        except Exception as e:
            self.logger.error(f"Failed to cleanup old data: {e}")
    
    def _get_risk_level(self, species):
        """Determine risk level for species."""
        species_lower = species.lower()
        
        high_risk = [s.lower() for s in self.config['wildlife_classes']['high_risk']]
        medium_risk = [s.lower() for s in self.config['wildlife_classes']['medium_risk']]
        low_risk = [s.lower() for s in self.config['wildlife_classes']['low_risk']]
        
        if species_lower in high_risk:
            return 'HIGH'
        elif species_lower in medium_risk:
            return 'MEDIUM'
        elif species_lower in low_risk:
            return 'LOW'
        
        return 'UNKNOWN'
