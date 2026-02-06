export interface Coordinates {
  latitude: number;
  longitude: number;
}

export interface User {
  username: string;
}

export interface Alert {
  id: string;
  userId: string; // The username of the user who sent the alert
  origin: Coordinates;
  message: string;
  radius: number; // in kilometers
  safetyTips: string;
  timestamp: number;
}