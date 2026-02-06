'''
import cv2
from ultralytics import YOLO

# Load both models
model1 = YOLO("yolov8n.pt")  # Pretrained on COCO
model2 = YOLO("runs/detect/train11/weights/best.pt")  # Your trained model

# Webcam (0 = default cam) or video file
cap = cv2.VideoCapture(0)
# cap = cv2.VideoCapture("wildlife_test_video.mp4")

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        print("Video ended or failed to capture.")
        break

    # Run inference with both models
    results1 = model1(frame, stream=True)  # YOLOv8n (COCO)
    results2 = model2(frame, stream=True)  # Your trained model

    # Draw results from model1 (blue)
    for r in results1:
        annotated_frame = r.plot(line_width=2, labels=True, conf=True)

    # Draw results from model2 (green overlay)
    for r in results2:
        annotated_frame = r.plot(line_width=2, labels=True, conf=True)

    # Show in a window
    cv2.imshow("Wildlife Detection (YOLOv8n + Best.pt)", annotated_frame)

    # Press 'q' to quit
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()

'''

import cv2
from ultralytics import YOLO

# Load your trained model
model = YOLO("yolo11n.pt")#yolov8n-oiv7.pt,

# Option 1: For webcam (0 = default camera)
#cap = cv2.VideoCapture(0)

# Option 2: For video file (uncomment and replace with path , wildlife_test_video.mp4)
cap = cv2.VideoCapture("video\elephant.mp4")

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        print("Video ended or failed to capture.")
        break

    # Run YOLO inference on the frame
    results = model(frame, stream=True)

    # Draw results on the frame
    for r in results:
        annotated_frame = r.plot()

        # Show in a window
        cv2.imshow("Wildlife Detection", annotated_frame)

    # Press 'q' to quit
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()

 
'''
import cv2
from ultralytics import YOLO
import sys
import os

# ------------------------------
# CONFIG
# ------------------------------
MODEL_PATH = "yolov8n-oiv7.pt"     # Your trained model
USE_WEBCAM = True                  # Set False to use a video file
VIDEO_PATH = "wildlife_test_video.mp4"  # Path to video file
OUTPUT_PATH = "wildlife_output.avi"     # Path to save output video
DISPLAY = True                     # Set False if running in headless environment
# ------------------------------

# Load YOLO model
print("Loading YOLO model...")
model = YOLO(MODEL_PATH)

# Select input source
if USE_WEBCAM:
    cap = cv2.VideoCapture(0)  # Webcam
else:
    if not os.path.exists(VIDEO_PATH):
        print(f"❌ Video file not found: {VIDEO_PATH}")
        sys.exit(1)
    cap = cv2.VideoCapture(VIDEO_PATH)

if not cap.isOpened():
    print("❌ Failed to open video source")
    sys.exit(1)

# Video writer for saving output
width, height = int(cap.get(3)), int(cap.get(4))
fourcc = cv2.VideoWriter_fourcc(*'XVID')
out = cv2.VideoWriter(OUTPUT_PATH, fourcc, 20.0, (width, height))

print("✅ Wildlife Detection Started...")
print("Press 'q' to quit (if display enabled).")

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        print("⚠️ Video ended or failed to capture.")
        break

    # Run YOLO inference
    results = model(frame, stream=True)

    for r in results:
        # Draw bounding boxes & labels
        annotated_frame = r.plot()

        # Save to output video
        out.write(annotated_frame)

        # Show live window if display is available
        if DISPLAY:
            cv2.imshow("Wildlife Detection", annotated_frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                cap.release()
                out.release()
                cv2.destroyAllWindows()
                sys.exit(0)

cap.release()
out.release()
if DISPLAY:
    cv2.destroyAllWindows()

print(f"✅ Processing complete. Output saved to {OUTPUT_PATH}")'''
