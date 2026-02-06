import cv2
from ultralytics import YOLO

# Load your trained model
model = YOLO("runs/detect/train11/weights/best.pt")
model.val()
'''
# Option 1: For webcam (0 = default camera)
cap = cv2.VideoCapture(0)

# Option 2: For video file (uncomment and replace with path)
# cap = cv2.VideoCapture("wildlife_test_video.mp4")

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