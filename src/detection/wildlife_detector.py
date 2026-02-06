
import cv2
import numpy as np
from ultralytics import YOLO
import logging
import time
from pathlib import Path

class WildlifeDetector:
    """YOLOv8-based wildlife detection system."""
    
    def __init__(self, config):
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        # Load YOLO model
        model_path = config['model'].get('custom_model_path')
        if model_path and Path(model_path).exists():
            self.model = YOLO(model_path)
            self.logger.info(f"Loaded custom model: {model_path}")
        else:
            self.model = YOLO(config['model']['name'])
            self.logger.info(f"Loaded pretrained model: {config['model']['name']}")
        
        # Detection parameters
        self.confidence_threshold = config['model']['confidence_threshold']
        self.iou_threshold = config['model']['iou_threshold']
        self.classes_of_interest = config['model']['classes_of_interest']
        
        # Wildlife classification
        self.wildlife_classes = config['wildlife_classes']
        self.last_alert_time = {}
        
        # COCO class names (for reference)
        self.coco_classes = {
            0: 'person', 15: 'cat', 16: 'dog', 17: 'horse', 18: 'sheep',
            19: 'cow', 20: 'elephant', 21: 'bear', 22: 'zebra', 23: 'giraffe'
        }
    
    def detect(self, frame, roi_coords=None):
        """
        Detect wildlife in frame.
        
        Args:
            frame: Input image frame
            roi_coords: Region of Interest coordinates [(x1,y1), (x2,y2), ...]
            
        Returns:
            List of detection dictionaries
        """
        detections = []
        
        # Run YOLO detection
        results = self.model(
            frame,
            conf=self.confidence_threshold,
            iou=self.iou_threshold,
            classes=self.classes_of_interest,
            verbose=False
        )
        
        for result in results:
            boxes = result.boxes
            if boxes is not None:
                for box in boxes:
                    # Extract detection data
                    x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                    confidence = box.conf[0].cpu().numpy()
                    class_id = int(box.cls[0].cpu().numpy())
                    
                    # Get center point for ROI checking
                    center_x = int((x1 + x2) / 2)
                    center_y = int((y1 + y2) / 2)
                    
                    # Check if detection is within ROI
                    if roi_coords and not self._point_in_roi(center_x, center_y, roi_coords):
                        continue
                    
                    # Get class name
                    class_name = self.coco_classes.get(class_id, f"class_{class_id}")
                    
                    detection = {
                        'bbox': [int(x1), int(y1), int(x2), int(y2)],
                        'confidence': float(confidence),
                        'class_id': class_id,
                        'class_name': class_name,
                        'center': [center_x, center_y],
                        'timestamp': time.time()
                    }
                    
                    detections.append(detection)
        
        return detections
    
    def _point_in_roi(self, x, y, roi_coords):
        """Check if point is within Region of Interest polygon."""
        if not roi_coords or len(roi_coords) < 3:
            return True
        
        roi_array = np.array(roi_coords, np.int32)
        return cv2.pointPolygonTest(roi_array, (x, y), False) >= 0
    
    def should_alert(self, detection):
        """
        Determine if detection should trigger an alert.
        
        Args:
            detection: Detection dictionary
            
        Returns:
            bool: Whether to send alert
        """
        class_name = detection['class_name']
        current_time = time.time()
        
        # Check cooldown period
        if class_name in self.last_alert_time:
            time_diff = current_time - self.last_alert_time[class_name]
            if time_diff < self.config['alerts']['cooldown_seconds']:
                return False
        
        # Check if species requires alerting
        all_species = []
        all_species.extend(self.wildlife_classes['high_risk'])
        all_species.extend(self.wildlife_classes['medium_risk'])
        all_species.extend(self.wildlife_classes['low_risk'])
        
        if class_name.lower() in [species.lower() for species in all_species]:
            self.last_alert_time[class_name] = current_time
            return True
        
        return False
    
    def get_risk_level(self, class_name):
        """Get risk level for detected species."""
        class_name_lower = class_name.lower()
        
        if class_name_lower in [s.lower() for s in self.wildlife_classes['high_risk']]:
            return 'HIGH'
        elif class_name_lower in [s.lower() for s in self.wildlife_classes['medium_risk']]:
            return 'MEDIUM'
        elif class_name_lower in [s.lower() for s in self.wildlife_classes['low_risk']]:
            return 'LOW'
        
        return 'UNKNOWN'
    
    def draw_detections(self, frame, detections, roi_coords=None):
        """
        Draw detection boxes and ROI on frame.
        
        Args:
            frame: Input image
            detections: List of detections
            roi_coords: ROI coordinates
            
        Returns:
            Annotated frame
        """
        annotated_frame = frame.copy()
        
        # Draw ROI if specified
        if roi_coords and len(roi_coords) >= 3:
            roi_array = np.array(roi_coords, np.int32)
            cv2.polylines(
                annotated_frame, 
                [roi_array], 
                True, 
                self.config['roi']['roi_color'], 
                2
            )
            
            # Add ROI label
            cv2.putText(
                annotated_frame,
                "MONITORING ZONE",
                (roi_coords[0][0], roi_coords[0][1] - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                self.config['roi']['roi_color'],
                2
            )
        
        # Draw detections
        for detection in detections:
            x1, y1, x2, y2 = detection['bbox']
            class_name = detection['class_name']
            confidence = detection['confidence']
            risk_level = self.get_risk_level(class_name)
            
            # Color coding based on risk level
            colors = {
                'HIGH': (0, 0, 255),     # Red
                'MEDIUM': (0, 165, 255), # Orange
                'LOW': (0, 255, 0),      # Green
                'UNKNOWN': (128, 128, 128) # Gray
            }
            
            color = colors.get(risk_level, colors['UNKNOWN'])
            
            # Draw bounding box
            cv2.rectangle(annotated_frame, (x1, y1), (x2, y2), color, 2)
            
            # Draw label
            label = f"{class_name} {confidence:.2f} ({risk_level})"
            label_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)[0]
            
            # Background for text
            cv2.rectangle(
                annotated_frame,
                (x1, y1 - label_size[1] - 10),
                (x1 + label_size[0], y1),
                color,
                -1
            )
            
            # Text
            cv2.putText(
                annotated_frame,
                label,
                (x1, y1 - 5),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (255, 255, 255),
                2
            )
        
        # Add system info
        info_text = f"Detections: {len(detections)} | Status: MONITORING"
        cv2.putText(
            annotated_frame,
            info_text,
            (10, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 0),
            2
        )
        
        return annotated_frame
