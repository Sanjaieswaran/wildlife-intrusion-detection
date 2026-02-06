
import cv2
import time
import requests
from ultralytics import YOLO

# Load the YOLOv8 model
model = YOLO('yolov8n.pt')

# COCO classes for animals of interest (example: using 'bear' and 'horse' as stand-ins)
# You can find the full list of COCO classes and their indices online.
# For this example, let's assume:
# person: 0, bicycle: 1, car: 2, motorcycle: 3, airplane: 4, bus: 5, train: 6, truck: 7, boat: 8,
# traffic light: 9, fire hydrant: 10, stop sign: 11, parking meter: 12, bench: 13, bird: 14,
# cat: 15, dog: 16, horse: 17, sheep: 18, cow: 19, elephant: 20, bear: 21, zebra: 22, giraffe: 23
ANIMAL_CLASSES = [0,17, 20, 21] # Example: horse, elephant, bear

# Cooldown mechanism
last_alert_time = {} # Dictionary to store last alert time for each animal type

def send_alert(animal_type, latitude, longitude):
    """Sends a POST request to the backend."""
    global last_alert_time
    
    current_time = time.time()
    
    if animal_type in last_alert_time and (current_time - last_alert_time[animal_type]) < 30:
        print(f"Cooldown active for {animal_type}. Not sending alert.")
        return
        
    try:
        payload = {
            "animal_type": animal_type,
            "latitude": latitude,
            "longitude": longitude
        }
        response = requests.post("http://localhost:5000/api/report-intrusion", json=payload)
        if response.status_code == 200:
            print(f"Successfully reported {animal_type} intrusion.")
            last_alert_time[animal_type] = current_time
        else:
            print(f"Failed to report intrusion. Status code: {response.status_code}")
    except requests.exceptions.RequestException as e:
        print(f"Error sending request: {e}")

def start_detection():
    """Starts the webcam and runs YOLOv8 detection."""
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Error: Could not open webcam.")
        return

    # Mock GPS coordinates for the camera's location
    camera_latitude = 40.7128
    camera_longitude = -74.0060

    while True:
        success, frame = cap.read()
        if not success:
            break

        # Perform detection
        results = model(frame)

        # Process results
        for result in results:
            for box in result.boxes:
                if box.conf > 0.6 and int(box.cls) in ANIMAL_CLASSES:
                    class_id = int(box.cls)
                    animal_name = model.names[class_id]
                    
                    print(f"Detected {animal_name} with confidence {box.conf.item():.2f}")
                    
                    # For demonstration, we use the camera's static location.
                    # In a real-world scenario, you might have different GPS data per camera.
                    send_alert(animal_name, camera_latitude, camera_longitude)

        # Display the frame
        cv2.imshow("Wildlife Detection", results[0].plot())

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    start_detection()
