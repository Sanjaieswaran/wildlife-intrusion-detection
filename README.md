# Wildlife Intrusion Detection System

An AI-powered system designed to detect wild animals in real-time using computer vision and alert relevant authorities to prevent human-wildlife conflict.

## 🚀 Features

*   **Real-time Detection**: Uses YOLOv8 (or compatible models) to detect wildlife in video streams.
*   **Multi-Channel Alerts**: Sends alerts via Telegram, Email, and Desktop notifications when high-risk animals are detected.
*   **Web Dashboard**: Interactive dashboard to view live feed, detection statistics, and historical logs.
*   **Intelligent Chatbot**: Built-in data assistant to query detection history (counts, trends, summaries).
*   **Region of Interest (ROI)**: Configurable monitoring zones to reduce false positives.
*   **Database Integration**: Stores detection metadata and images for audit and analysis.

## 🛠️ Tech Stack

*   **Core**: Python 3.8+
*   **Computer Vision**: OpenCV, Ultralytics YOLO
*   **Web Framework**: Flask, Flask-SocketIO
*   **Database**: SQLite
*   **Frontend**: HTML5, JavaScript (modules for charts and interactions)

## 📋 Prerequisites

*   Python 3.8 or higher installed.
*   A webcam or video file for input.
*   (Optional) Telegram Bot Token and Chat ID for alerts.
*   (Optional) Gmail account (with App Password) for email alerts.

## 📦 Installation

1.  **Clone the Repository**
    ```bash
    git clone https://github.com/Start-Trak/wildlife-intrusion-detection.git
    cd wildlife-intrusion-detection
    ```

2.  **Create a Virtual Environment**
    ```bash
    python -m venv venv
    # Windows
    venv\Scripts\activate
    # Linux/Mac
    source venv/bin/activate
    ```

3.  **Install Dependencies**
    ```bash
    pip install -r requirements.txt
    ```

## ⚙️ Configuration

The system is highly configurable via `config.yaml`.

1.  **Open `config.yaml`** in your preferred editor.
2.  **Model Settings**: Adjust `confidence_threshold` or `classes_of_interest` as needed.
3.  **Alerts Setup**:
    *   **Telegram**: Replace `YOUR_TELEGRAM_BOT_TOKEN` and `YOUR_TELEGRAM_CHAT_ID` with your actual credentials.
    *   **Email**: Update `sender_email`, `sender_password` (use App Password), and `recipient_emails`.
4.  **Camera**: Set `source: 0` for webcam or provide a path to a video file.

> **Note**: Never commit your real API keys or passwords to version control.

## ▶️ Usage

1.  **Start the Application**
    ```bash
    python main.py
    ```

2.  **Access the Dashboard**
    *   Open your browser and navigate to `http://127.0.0.1:5000`.
    *   **Monitoring**: View the live video feed and ROI overlay.
    *   **Data**: Analyze detection graphs and logs.
    *   **Chatbot**: Ask questions like "How many elephants were seen today?".

3.  **Stop the System**
    *   Press `q` in the video window or `Ctrl+C` in the terminal.

## 📂 Project Structure

```
.
├── config.yaml          # Main configuration file
├── main.py              # Entry point
├── requirements.txt     # Python dependencies
├── src/
│   ├── alerts/          # Alert management logic
│   ├── dashboard/       # Flask web application
│   ├── detection/       # YOLO detection logic
│   └── utils/           # Database and helper utilities
├── static/              # Generated assets (images)
└── README.md            # Project documentation
```

## 🤝 Contributing

Contributions are welcome! Please fork the repository and submit a Pull Request.

## 📄 License

[MIT License](LICENSE)
