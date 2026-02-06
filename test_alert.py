import requests

# ---------------------------------------------------------
# PASTE YOUR TOKEN BELOW
# ---------------------------------------------------------
TARGET_TOKEN = "ExponentPushToken[xrfZWqIOHir-gCYkfubU-E]" 
# ---------------------------------------------------------

def send_tiger_alert():
    print("🐅 TIGER DETECTED! Sending alert to phone...")
    
    url = "https://exp.host/--/api/v2/push/send"
    
    # The message payload
    payload = {
        "to": TARGET_TOKEN,
        "title": "⚠️ TIGER DETECTED",
        "body": "Critical Alert: Animal detected in Sector 4!",
        "sound": "default",
        "data": {
            "species": "Tiger",
            "image": "https://upload.wikimedia.org/wikipedia/commons/3/3f/Walking_tiger_female.jpg" 
        }
    }

    try:
        response = requests.post(url, json=payload)
        response.raise_for_status() # Check for HTTP errors
        print("✅ Alert sent successfully!")
        print("Response:", response.json())
    except Exception as e:
        print(f"❌ Failed to send alert: {e}")

if __name__ == "__main__":
    send_tiger_alert()
