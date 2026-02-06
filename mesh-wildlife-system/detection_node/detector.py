import json
import time
from datetime import datetime

def detect_wildlife():
    # Simulated detection (replace with AI later)
    detected_animal = "Elephant"
    risk_level = "HIGH"

    alert = {
        "animal": detected_animal,
        "risk": risk_level,
        "location": "Forest Zone A",
        "timestamp": datetime.now().isoformat()
    }

    with open("alert.json", "w") as f:
        json.dump(alert, f, indent=4)

    print("🚨 ALERT GENERATED:")
    print(alert)

if __name__ == "__main__":
    print("Monitoring camera...")
    time.sleep(3)  # simulate processing
    detect_wildlife()
