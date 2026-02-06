from flask import Flask, render_template, jsonify, Response, request
from flask_socketio import SocketIO, emit
import sqlite3
from datetime import datetime, timedelta
import logging
import time

def create_dashboard_app(config, system):
    """Create and configure Flask application."""
    app = Flask(__name__)
    socketio = SocketIO(app, cors_allowed_origins="*")
    
    logger = logging.getLogger(__name__)
    db_path = config['database']['path']

    # --- Database Connection ---
    def get_db_connection():
        conn = sqlite3.connect(db_path, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        return conn

    # --- WebSocket Event Emitter ---
    def send_animal_alert(data):
        """Function to be called from the detection logic to send an alert."""
        with app.app_context():
            socketio.emit('animal_alert', data)

    # Add the function to the system object so it can be called from main.py
    system.send_animal_alert = send_animal_alert

    # --- Page Routes ---
    @app.route('/')
    def monitoring():
        return render_template('monitoring.html')

    @app.route('/data')
    def data():
        return render_template('data.html')

    @app.route('/chatbot')
    def chatbot_page():
        return render_template('chatbot.html')

    # --- Test route to trigger an alert ---
    @app.route('/trigger-alert')
    def trigger_alert():
        """Endpoint to test WebSocket alerts."""
        test_data = {
            'type': 'animal_detected',
            'timestamp': datetime.now().isoformat(),
            'details': 'Test: A wild animal has been spotted on Camera 1.'
        }
        send_animal_alert(test_data)
        return jsonify(success=True, message="Test alert sent.")

    # --- Video Stream Endpoint (Corrected Logic) ---
    def generate_frames():
        """Streams the processed frames from the main detection loop in main.py."""
        while True:
            time.sleep(0.05) # Yield frames at ~20fps to prevent high CPU usage
            with system.frame_lock:
                if system.latest_processed_frame is None:
                    continue
                frame_bytes = system.latest_processed_frame
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')

    @app.route('/video')
    def video():
        return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')
    
    # --- API Endpoint ---
    @app.route('/api/stats')
    def get_stats():
        try:
            conn = get_db_connection()
            total_detections = conn.execute('SELECT COUNT(*) as count FROM detections').fetchone()['count']
            today = datetime.now().strftime('%Y-%m-%d')
            today_detections = conn.execute('SELECT COUNT(*) as count FROM detections WHERE DATE(created_at) = ?', (today,)).fetchone()['count']
            species_stats = conn.execute('SELECT species, COUNT(*) as count, AVG(confidence) as avg_confidence FROM detections GROUP BY species ORDER BY count DESC').fetchall()
            recent_alerts = conn.execute('SELECT species, confidence, created_at, risk_level, image_path FROM detections WHERE alert_sent = 1 ORDER BY created_at DESC LIMIT 10').fetchall()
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

    # --- Chatbot Logic: Helper Functions ---
    def parse_message(message, cursor):
        intent, entities = None, {}
        if any(keyword in message for keyword in ['how many', 'count', 'total']):
            intent = 'get_count'
        elif any(keyword in message for keyword in ['last', 'latest', 'most recent']):
            intent = 'get_last_detection'
        elif any(keyword in message for keyword in ['summary', 'show me', 'list all']):
            intent = 'get_summary'
        elif any(keyword in message for keyword in ['most common', 'most frequent', 'peak activity']):
            intent = 'get_trend'
        elif any(keyword in message for keyword in ['help', 'what do you do']):
            intent = 'get_info'

        if 'today' in message: entities['timeframe'] = 'today'
        elif 'yesterday' in message: entities['timeframe'] = 'yesterday'
        
        known_species = [row['species'] for row in cursor.execute("SELECT DISTINCT species FROM detections").fetchall()]
        for s in known_species:
            if s in message:
                entities['species'] = s
                break
        return intent, entities

    def handle_get_count(entities, cursor):
        sql, params, where_clauses = "SELECT COUNT(*) as count FROM detections", [], []
        if 'species' in entities:
            where_clauses.append("species = ?")
            params.append(entities['species'])
        if entities.get('timeframe') == 'today':
            where_clauses.append("DATE(created_at) = ?")
            params.append(datetime.now().strftime('%Y-%m-%d'))
        elif entities.get('timeframe') == 'yesterday':
            where_clauses.append("DATE(created_at) = ?")
            params.append((datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d'))
        if where_clauses:
            sql += " WHERE " + " AND ".join(where_clauses)
        count = cursor.execute(sql, params).fetchone()['count']
        species_part = f" for '{entities.get('species')}'" if 'species' in entities else ""
        time_part = f" for {entities.get('timeframe')}" if 'timeframe' in entities else ""
        return f"I found {count} detections{species_part}{time_part}."

    def handle_get_last_detection(entities, cursor):
        record = cursor.execute("SELECT species, created_at FROM detections ORDER BY created_at DESC LIMIT 1").fetchone()
        if record:
            return f"The last detection was a {record['species']} at {datetime.fromisoformat(record['created_at']).strftime('%I:%M %p, %b %d')}."
        return "No detections recorded yet."

    def handle_get_summary(entities, cursor):
        timeframe = entities.get('timeframe', 'today') # Default to today
        if timeframe == 'today':
            date_to_check = datetime.now().strftime('%Y-%m-%d')
        elif timeframe == 'yesterday':
            date_to_check = (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d')
        else:
            return "I can provide a summary for 'today' or 'yesterday'."
        records = cursor.execute("SELECT species, created_at FROM detections WHERE DATE(created_at) = ? ORDER BY created_at DESC", (date_to_check,)).fetchall()
        if not records: return f"There were no detections recorded for {timeframe}."
        summary_list = [f"- A {row['species']} was seen at {datetime.fromisoformat(row['created_at']).strftime('%I:%M %p')}." for row in records]
        return f"Here is a summary of detections from {timeframe}:\n" + "\n".join(summary_list)

    def handle_get_trend(entities, cursor, user_message):
        if "most common" in user_message or "most frequent" in user_message:
            record = cursor.execute("SELECT species, COUNT(*) as count FROM detections GROUP BY species ORDER BY count DESC LIMIT 1").fetchone()
            if record: return f"The most frequently detected animal is the '{record['species']}', with {record['count']} sightings."
            return "Not enough data to determine the most common animal."
        if "peak activity" in user_message:
            record = cursor.execute("SELECT strftime('%H', created_at) as hour, COUNT(*) as count FROM detections GROUP BY hour ORDER BY count DESC LIMIT 1").fetchone()
            if record:
                hour = int(record['hour'])
                period, display_hour = ("AM", hour) if hour < 12 else ("PM", hour - 12)
                display_hour = 12 if display_hour == 0 else display_hour
                return f"Peak activity is around {display_hour}:00 {period}."
            return "Not enough data to determine a peak activity time."
        return "I can find the 'most common' animal or 'peak activity' time."

    # --- Main Chatbot Route ---
    @app.route('/ask_chatbot', methods=['POST'])
    def ask_chatbot():
        user_message = request.json.get('message', '').lower()
        bot_response = "Sorry, I don't understand. Try asking 'help' to see what I can do."
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            intent, entities = parse_message(user_message, cursor)
            intent_handlers = {
                'get_count': handle_get_count,
                'get_last_detection': handle_get_last_detection,
                'get_summary': handle_get_summary,
                'get_trend': lambda e, c: handle_get_trend(e, c, user_message)
            }
            if intent in intent_handlers:
                bot_response = intent_handlers[intent](entities, cursor)
            elif intent == 'get_info':
                bot_response = "I am a data assistant for the Wildlife Detection System. You can ask me for counts, summaries, and trends from our detection history."
        except Exception as e:
            logger.error(f"Chatbot logic failed: {e}")
            bot_response = "Sorry, I had trouble processing that request."
        finally:
            conn.close()
        return jsonify({'response': bot_response})

    return app, socketio