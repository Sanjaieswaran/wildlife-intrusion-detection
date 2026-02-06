from flask import Flask, jsonify
import json

app = Flask(__name__)

@app.route("/alert")
def send_alert():
    with open("../detection_node/alert.json", "r") as f:
        alert = json.load(f)
    return jsonify(alert)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
