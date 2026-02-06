'''
import cv2
cap=cv2.VideoCapture(0)
while cap.isOpened():
    ret,frame=cap.read()
    if not ret:
        break
    cv2.imshow('wild',frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()


'''































import cv2
from ultralytics import YOLO

model=YOLO('yolov8n.pt')
cap = cv2.VideoCapture(0)

while cap.isOpened():
    ret,frame = cap.read()

    if not ret:
        break
    
    

   
    annotated_frame=frame.plot()
    cv2.imshow('wild',annotated_frame)


    if  cv2.waitKey(1) & 0xFF == ord('q'):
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