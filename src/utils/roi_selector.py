# Create ROI selector utility and save all components to CSV files
roi_selector_content = """
ROI Selector Module
==================

Interactive Region of Interest selection for wildlife monitoring zones.
"""

import cv2
import numpy as np
import logging

class ROISelector:
    """Interactive ROI (Region of Interest) selector for defining monitoring zones."""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.drawing = False
        self.roi_points = []
        self.temp_point = None
        
    def select_roi(self, frame):
        """
        Interactive ROI selection on frame.
        
        Args:
            frame: Input image frame
            
        Returns:
            List of ROI coordinates [(x1,y1), (x2,y2), ...]
        """
        self.roi_points = []
        self.drawing = False
        
        # Create window and set mouse callback
        cv2.namedWindow('ROI Selection', cv2.WINDOW_NORMAL)

        cv2.setMouseCallback('ROI Selection', self._mouse_callback)
        
        display_frame = frame.copy()
        
        print("ROI Selection Instructions:")
        print("- Left click to add points")
        print("- Right click to remove last point")
        print("- Press SPACE to finish selection")
        print("- Press ESC to cancel")
        
        while True:
            # Draw current ROI
            temp_frame = display_frame.copy()
            
            # Draw completed polygon
            if len(self.roi_points) > 2:
                pts = np.array(self.roi_points, np.int32)
                cv2.fillPoly(temp_frame, [pts], (0, 255, 0, 50))
                cv2.polylines(temp_frame, [pts], True, (0, 255, 0), 2)
            
            # Draw current points
            for i, point in enumerate(self.roi_points):
                cv2.circle(temp_frame, point, 5, (0, 255, 0), -1)
                cv2.putText(temp_frame, str(i+1), 
                           (point[0]+10, point[1]-10),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
            
            # Draw lines between points
            if len(self.roi_points) > 1:
                for i in range(len(self.roi_points)-1):
                    cv2.line(temp_frame, self.roi_points[i], self.roi_points[i+1], (0, 255, 0), 2)
            
            # Draw temporary line to mouse
            if self.temp_point and len(self.roi_points) > 0:
                cv2.line(temp_frame, self.roi_points[-1], self.temp_point, (0, 255, 255), 1)
            
            # Add instructions
            cv2.putText(temp_frame, f"Points: {len(self.roi_points)}", 
                       (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            cv2.putText(temp_frame, "SPACE: Finish | ESC: Cancel", 
                       (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            
            cv2.imshow('ROI Selection', temp_frame)
            
            key = cv2.waitKey(1) & 0xFF
            if key == 32:  # Space key - finish selection
                if len(self.roi_points) >= 3:
                    break
                else:
                    print("Need at least 3 points to define ROI")
            elif key == 27:  # Escape key - cancel
                self.roi_points = []
                break
        
        cv2.destroyWindow('ROI Selection')
        
        if self.roi_points:
            self.logger.info(f"ROI selected with {len(self.roi_points)} points")
        else:
            self.logger.info("ROI selection cancelled")
        
        return self.roi_points
    
    def _mouse_callback(self, event, x, y, flags, param):
        """Mouse callback for ROI selection."""
        if event == cv2.EVENT_LBUTTONDOWN:
            # Add point
            self.roi_points.append((x, y))
            print(f"Added point {len(self.roi_points)}: ({x}, {y})")
            
        elif event == cv2.EVENT_RBUTTONDOWN:
            # Remove last point
            if self.roi_points:
                removed = self.roi_points.pop()
                print(f"Removed point: {removed}")
                
        elif event == cv2.EVENT_MOUSEMOVE:
            # Update temporary point for preview
            self.temp_point = (x, y)
    
    def load_roi_from_config(self, roi_coordinates):
        """Load ROI from configuration."""
        if roi_coordinates and isinstance(roi_coordinates, list):
            return [(int(x), int(y)) for x, y in roi_coordinates]
        return []
    
    def save_roi_to_config(self, roi_points, config_path="config.yaml"):
        """Save ROI points to configuration file."""
        try:
            import yaml
            
            # Load existing config
            with open(config_path, 'r') as file:
                config = yaml.safe_load(file)
            
            # Update ROI coordinates
            config['roi']['coordinates'] = roi_points
            
            # Save back to file
            with open(config_path, 'w') as file:
                yaml.dump(config, file, default_flow_style=False)
            
            self.logger.info(f"ROI saved to {config_path}")
            
        except Exception as e:
            self.logger.error(f"Failed to save ROI to config: {e}")

# Create CSV file with all the project components
import pandas as pd

project_components = {
    'Component': [
        'main.py',
        'config.yaml', 
        'requirements.txt',
        'src/detection/wildlife_detector.py',
        'src/alerts/alert_manager.py',
        'src/dashboard/app.py',
        'src/utils/database_manager.py',
        'src/utils/roi_selector.py',
        'src/preprocessing/data_loader.py',
        'src/preprocessing/augmentation.py',
        'notebooks/training_notebook.ipynb',
        'tests/test_detection.py',
        'docs/README.md',
        'docs/SETUP.md',
        'docs/API.md'
    ],
    'Description': [
        'Main application entry point with system orchestration',
        'YAML configuration file for all system settings',
        'Python package dependencies for the project',
        'YOLOv8-based wildlife detection with ROI support',
        'Multi-channel alert system (Telegram, Email, SMS, Desktop)',
        'Flask web dashboard for monitoring and visualization',
        'SQLite database manager for detection storage',
        'Interactive ROI selection utility',
        'Data loading utilities for training datasets',
        'Image augmentation pipeline for model training',
        'Jupyter notebook for model training and evaluation',
        'Unit tests for detection functionality',
        'Project documentation and usage guide',
        'Installation and setup instructions',
        'API documentation for dashboard endpoints'
    ],
    'Priority': [
        'Critical',
        'Critical',
        'Critical', 
        'Critical',
        'High',
        'High',
        'High',
        'Medium',
        'Medium',
        'Medium',
        'Low',
        'Low',
        'High',
        'High',
        'Medium'
    ],
    'Lines_of_Code': [
        250,
        80,
        30,
        200,
        280,
        180,
        150,
        120,
        80,
        60,
        200,
        100,
        100,
        80,
        60
    ]
}

components_df = pd.DataFrame(project_components)
components_df.to_csv('wildlife_detection_components.csv', index=False)

print("Wildlife Detection System - Project Components Summary:")
print("=" * 60)
print(components_df.to_string(index=False))

print(f"\n✅ Project components saved to: wildlife_detection_components.csv")
print(f"📊 Total components: {len(components_df)}")
print(f"💻 Estimated total lines of code: {components_df['Lines_of_Code'].sum()}")