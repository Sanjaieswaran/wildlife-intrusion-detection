import { io, Socket } from 'socket.io-client';

const SOCKET_URL = 'http://localhost:5000'; // Ensure this matches your backend URL

class SocketService {
  private socket: Socket | null = null;

  connect(): void {
    if (!this.socket) {
      this.socket = io(SOCKET_URL, {
        transports: ['websocket'], // Force WebSocket connection
      });

      this.socket.on('connect', () => {
        console.log('Socket.IO connected successfully.');
      });

      this.socket.on('disconnect', () => {
        console.log('Socket.IO disconnected.');
      });

      this.socket.on('connect_error', (error) => {
        console.error('Socket.IO connection error:', error);
      });
    }
  }

  disconnect(): void {
    if (this.socket) {
      this.socket.disconnect();
      this.socket = null;
    }
  }

  on(eventName: string, callback: (data: any) => void): void {
    this.socket?.on(eventName, callback);
  }

  off(eventName: string): void {
    this.socket?.off(eventName);
  }
}

export const socketService = new SocketService();