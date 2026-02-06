import cv2
from ultralytics import YOLO

model=YOLO('models/last.pt')
cap=cv2.VideoCapture(0)

while cap.isOpened():
    ret,frame=cap.read()

    if not ret:
        break

    results=model(frame)

    for r in results:
        annotated_frame=r.plot()

        cv2.imshow('wild',annotated_frame)
    
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break
    
cap.release()
cv2.destroyAllWindows()