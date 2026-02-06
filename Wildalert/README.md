
# Wildlife Intrusion Detection System - Integration Guide

This guide explains how to run the complete system locally for testing.

## 1. Prerequisites

*   **Python:** Make sure you have Python installed with the required libraries: `opencv-python`, `requests`, `ultralytics`. You can install them using pip:
    ```bash
    pip install opencv-python requests ultralytics
    ```
*   **Node.js:** Ensure you have Node.js and npm installed.
*   **MongoDB:** A running MongoDB instance is required.

## 2. Setup and Running the Backend (Node.js)

1.  **Navigate to the backend directory:**
    ```bash
    cd Wildalert/backend
    ```

2.  **Install dependencies:**
    ```bash
    npm install express mongoose body-parser
    ```

3.  **Set up the database:**
    *   Make sure your MongoDB server is running.
    *   The backend will automatically create the `wildlife_alert` database and the `users` collection when it first connects.
    *   **IMPORTANT:** You need to manually insert at least one user with a GeoJSON location into the `users` collection for the system to have anyone to alert. You can do this via the MongoDB shell (`mongosh`):

        ```javascript
        use wildlife_alert;

        db.users.insertOne({
          "name": "Test User 1",
          "deviceToken": "some-device-token-abc-123",
          "location": {
            "type": "Point",
            "coordinates": [-74.005, 40.712] // [longitude, latitude] near the camera's mock location
          }
        });

        // Add more users as needed
        db.users.insertOne({
          "name": "Test User 2 (out of range)",
          "deviceToken": "some-device-token-def-456",
          "location": {
            "type": "Point",
            "coordinates": [-75.000, 41.000] // Further away
          }
        });
        ```
    *   The Mongoose schema automatically creates the `2dsphere` index on the `location` field. You can verify this in the MongoDB shell: `db.users.getIndexes()`.

4.  **Start the server:**
    ```bash
    node server.js
    ```
    The server will start on `http://localhost:5000`.

## 3. Running the AI Detection Script (Python)

1.  **Navigate to the project's root `Wildalert` directory:**
    ```bash
    cd Wildalert 
    ```

2.  **Run the Python script:**
    ```bash
    python yolo_detector.py
    ```

3.  A window will open showing your webcam feed. If an animal from the `ANIMAL_CLASSES` list (e.g., a horse, elephant, or bear from the COCO dataset) is detected with a confidence score above 0.6, the script will print a detection message to the console.

4.  It will then send a POST request to your running Node.js backend.

## 4. Testing the "Cell Broadcast"

*   When the Python script sends an alert, look at the **Node.js server console output**.
*   You should see a message like: `ALERT SENT TO USER: Test User 1 at device token some-device-token-abc-123`.
*   The message for "Test User 2" should not appear because their location is outside the 2km radius.
*   The Python script will enforce a 30-second cooldown per animal type, so you won't see repeated alerts for the same animal within that window. This prevents spamming the backend.

This completes the local testing setup. You have the AI detection running, the backend processing intrusions, and the geospatial query correctly identifying and "alerting" users in the vicinity.


(venv) PS D:\trail\exported-assets\Wildalert\backend> Invoke-RestMethod -Method Post -Uri "http://localhost:5000/api/register" -ContentType "application/json" -Body '{"name": "Forest Ranger", "deviceToken": "device-123", "latitude": 11.0, "longitude": 77.0}'
User registered successfully!
(venv) PS D:\trail\exported-assets\Wildalert\backend> Invoke-RestMethod -Method Post -Uri "http://localhost:5000/api/report-intrusion" -ContentType "application/json" -Body '{"animal_type": "Elephant", "latitude": 11.001, "longitude": 77.001}'
Alert processed for Elephant. Notified 1 users.
(venv) PS D:\trail\exported-assets\Wildalert\backend> 