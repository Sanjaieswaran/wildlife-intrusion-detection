
import sys
import os
from flask_socketio import SocketIO


def check_environment():
    """
    Checks if the script is running in a virtual environment and if dependencies are installed.
    """
    
    if not (hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix)):
        print("ERROR: This script is not running in a virtual environment.", file=sys.stderr)
        print("Please create and activate a virtual environment before running.", file=sys.stderr)
        sys.exit(1)

    
    try:
        
        from flask_socketio import SocketIO
    except ImportError:
        print("ERROR: Required Python packages are not installed.", file=sys.stderr)
        print("Please install the dependencies by running:", file=sys.stderr)
        print("pip install -r requirements.txt", file=sys.stderr)
        sys.exit(1)

check_environment()


import cv2
import yaml
import logging
import argparse
from pathlib import Path
from src.detection.wildlife_detector import WildlifeDetector
from src.alerts.alert_manager import AlertManager
from src.dashboard.app import create_dashboard_app
from src.utils.database_manager import DatabaseManager
from src.utils.roi_selector import ROISelector
import threading
import queue
import time
from datetime import datetime

def setup_logging(config):
    """Setup logging configuration."""
    log_level = getattr(logging, config['logging']['level'].upper())
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(config['logging']['file']),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger(__name__)

def load_config(config_path="config.yaml"):
    """Load configuration from YAML file."""
    with open(config_path, 'r') as file:
        return yaml.safe_load(file)

class WildlifeDetectionSystem:
    """Main Wildlife Detection System Controller."""
    
    def __init__(self, config_path="config.yaml", socketio=None):
        self.config = load_config(config_path)
        self.logger = setup_logging(self.config)
        
        
        self.detector = WildlifeDetector(self.config)
        self.alert_manager = AlertManager(self.config, socketio=socketio)
        self.db_manager = DatabaseManager(self.config)
        self.roi_selector = ROISelector()
        
        
        self.running = False
        self.detection_queue = queue.Queue()
        self.latest_processed_frame = None
        self.frame_lock = threading.Lock()
        
        self.logger.info("Wildlife Detection System initialized successfully")
    def setup_roi(self, frame):
        """Setup Region of Interest interactively."""
        self.logger.info("Setting up Region of Interest (ROI)")
        if self.config['roi']['enabled'] and not self.config['roi']['coordinates']:
            roi_coords = self.roi_selector.select_roi(frame)
            self.config['roi']['coordinates'] = roi_coords
            self.logger.info(f"ROI coordinates set: {roi_coords}")
        return self.config['roi']['coordinates']
    

    def process_detection_queue(self):
        """Process detection results in a separate thread."""
        while self.running:
            try:
                detection_data = self.detection_queue.get(timeout=1)
                if detection_data:
                    self.db_manager.save_detection(detection_data)
                    if detection_data['alert_required']:
                        self.alert_manager.send_alert(detection_data)
            except queue.Empty:
                continue
            except Exception as e:
                self.logger.error(f"Error processing detection: {e}")
    
    def run_detection(self):
        """Main detection loop. This is the single source of camera frames."""
        cap = cv2.VideoCapture(self.config['camera']['source'])
        if not cap.isOpened():
            raise RuntimeError(f"Could not open camera source: {self.config['camera']['source']}")
        
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.config['camera']['resolution']['width'])
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.config['camera']['resolution']['height'])
        
        ret, first_frame = cap.read()
        roi_coords = self.setup_roi(first_frame) if ret and self.config['roi']['enabled'] else None
        
        self.logger.info("Starting wildlife detection...")
        frame_count = 0
        
        try:
            while self.running:
                ret, frame = cap.read()
                if not ret:
                    self.logger.warning("End of video stream or failed to read frame.")
                    break
                
                frame_count += 1
                detections = self.detector.detect(frame, roi_coords)
                display_frame = self.detector.draw_detections(frame, detections, roi_coords)#, roi_coords
                cv2.imshow('Wildlife Detection System', display_frame)
                
                
                with self.frame_lock:
                    _, buffer = cv2.imencode('.jpg', display_frame)
                    self.latest_processed_frame = buffer.tobytes()
                
                if detections:
                    for detection in detections:
                        now = datetime.now()
                        image_filename = f"frame_{now.strftime('%Y%m%d_%H%M%S')}_{frame_count}.jpg"
                        
                        
                        
                        save_directory = "./src/dashboard/static/detections"
                        image_path_to_save = f"{save_directory}/{image_filename}"
                        
                        
                        db_image_path = f"detections/{image_filename}"
                        
                        detection_data = {
                            'created_at': now,
                            'species': detection['class_name'],
                            'confidence': detection['confidence'],
                            'alert_required': self.detector.should_alert(detection),
                            'image_path': db_image_path 
                        }
                        
                        if self.config['storage']['save_images']:
                            
                            Path(save_directory).mkdir(parents=True, exist_ok=True)
                            cv2.imwrite(image_path_to_save, display_frame)
                            print(f" Image saved to: {image_path_to_save}") # Debug print
                        
                        self.detection_queue.put(detection_data)

                    '''for detection in detections:
                        now = datetime.now()
                        image_filename = f"frame_{now.strftime('%Y%m%d_%H%M%S')}_{frame_count}.jpg"
                        image_path_to_save = f"./src/dashboard/static/detections/{image_filename}"#image_path_to_save = f"./static/detections/{image_filename}"
                        db_image_path = f"detections/{image_filename}"
                        
                        detection_data = {
                            'created_at': now,
                            'species': detection['class_name'],
                            'confidence': detection['confidence'],
                            'alert_required': self.detector.should_alert(detection),
                            'image_path': db_image_path
                        }
                        
                        if self.config['storage']['save_images']:
                            Path("./static/detections").mkdir(parents=True, exist_ok=True)
                            cv2.imwrite(image_path_to_save, display_frame)
                        
                        self.detection_queue.put(detection_data)'''
                
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    self.logger.info("'q' pressed, stopping detection.")
                    break
                    
        finally:
            self.running = False
            cap.release()
            cv2.destroyAllWindows()
    
    def start(self):
        self.running = True
        processor_thread = threading.Thread(target=self.process_detection_queue, daemon=True)
        processor_thread.start()
        
        self.run_detection()
        
        self.logger.info("Waiting for processor thread to finish...")
        processor_thread.join()
        self.logger.info("Wildlife Detection System stopped")

def run_dashboard(app, socketio, config):
    """Run the web dashboard in a separate thread."""
    socketio.run(
        app,
        host=config['dashboard']['host'],
        port=config['dashboard']['port'],
        debug=config['dashboard']['debug'],
        use_reloader=False,
        allow_unsafe_werkzeug=True 
    )

def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description='Wildlife Intrusion Detection System')
    parser.add_argument('--config', '-c', default='config.yaml', help='Path to configuration file')
    args = parser.parse_args()
    
    try:
        config = load_config(args.config)
        
        system = WildlifeDetectionSystem(args.config, socketio=None)
        
        
        app, socketio = create_dashboard_app(config, system)
        
        
        system.alert_manager.socketio = socketio
        
        
        app.config['WILDLIFE_SYSTEM'] = system

        dashboard_thread = threading.Thread(target=run_dashboard, args=(app, socketio, config), daemon=True)
        dashboard_thread.start()
        
        system.start()
            
    except Exception as e:
        logging.critical(f"Failed to start system: {e}", exc_info=True)
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())
