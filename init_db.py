import sys
import os

# Add project root to sys.path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from src.utils.database_manager import DatabaseManager

if __name__ == "__main__":
    DatabaseManager({'database': {'path': './data/wildlife_detections.db'}})
    print("Database initialized successfully.")
